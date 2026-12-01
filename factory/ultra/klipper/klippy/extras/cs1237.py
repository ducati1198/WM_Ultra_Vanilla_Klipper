# CS1237 load cell ADC support for the WonderMaker CELL board firmware
# (commands config_cs1237 / query_cs1237 / cs1237_setup_home / query_cs1237_zero ...)
#
# Plain Python load cell driver. Written from the observed behaviour of the
# factory driver (same options, same MCU commands, same G-code commands, same
# log lines).
#
# This file may be distributed under the terms of the GNU GPLv3 license.
import logging
from . import bus, bulk_sensor

BATCH_UPDATES = 0.1
BYTES_PER_SAMPLE = 4
MAX_SAMPLES_PER_BLOCK = 52 // BYTES_PER_SAMPLE
UPDATE_INTERVAL = 0.1
MAX_CHIPS = 1
MAX_BULK_MSG_SIZE = 4
USE_SPEED = 640
# sample rate -> value of the chip's config register (gain 128, channel A)
CS1237_QUERY_RATES = {40: 28, 640: 44, 1280: 60}

_CHIP_WORDS = {2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth"}
_CHIP_TITLES = {2: "Second", 3: "Third", 4: "Fourth", 5: "Fifth", 6: "Sixth"}


def _sfx(num):
    # attribute suffix: chip 1 has none, chips 2-6 use their number
    return "" if num == 1 else str(num)


def _chip_index(chip, num):
    # 1-6 when that chip is selected and configured, else None
    if num == 1:
        return 1
    for n in (2, 3, 4, 5, 6):
        if num == n and getattr(chip, "has_%s_chip" % _CHIP_WORDS[n]):
            return n
    return None


def _raw32(d):
    return ((d[0] & 0xff) | ((d[1] & 0xff) << 8) | ((d[2] & 0xff) << 16)
            | ((d[3] & 0xff) << 24))


def _signed(cs1237_data):
    # 24 bit two's complement, as the factory module converts it
    if cs1237_data & 0x800000:
        read_data = cs1237_data & 0xfffffff
        read_data = (~read_data + 1) & 0xffffff
        return True, -read_data
    return False, cs1237_data & 0xfffffff


class CS1237Command:
    def __init__(self, config, chip):
        self.chip = chip
        self.config = config
        self.printer = config.get_printer()
        self.register_commands()
        self.last_val = 0
        self.current_chip = 1

    def register_commands(self):
        gcode = self.printer.lookup_object('gcode')
        gcode.register_command("WEIGHTING_DEBUG_QUERY",
                               self.cmd_WEIGHTING_DEBUG_QUERY,
                               desc=self.cmd_WEIGHTING_DEBUG_QUERY_help)
        gcode.register_command("CS_WEIGHT_BEGIN",
                               self.cmd_CS1237_WEIGHT_BEGIN,
                               desc=self.cmd_WEIGHTING_DEBUG_QUERY_help)
        gcode.register_command("CS_WEIGHT_READ_CONFIG",
                               self.cmd_WEIGHTING_CONFIG_READ,
                               desc=self.cmd_WEIGHTING_DEBUG_QUERY_help)
        gcode.register_command("WEIGHTING_DEBUG_ZERO_DATA",
                               self.cmd_CS1237_ZERO_DEBUG,
                               desc=self.cmd_WEIGHTING_DEBUG_QUERY_help)
        gcode.register_command("WEIGHTING_TEST",
                               self.cmd_CS1237_ZERO_DEBUG,
                               desc=self.cmd_WEIGHTING_DEBUG_QUERY_help)
        gcode.register_command("CS_WEIGHT_SWITCH",
                               self.cmd_CS_WEIGHT_SWITCH,
                               desc=self.cmd_CS_WEIGHT_SWITCH_help)
        gcode.register_command("CS_WEIGHT_TEST_SETUP",
                               self.cmd_CS_WEIGHT_TEST_SETUP,
                               desc=self.cmd_CS_WEIGHT_TEST_SETUP_help)
        gcode.register_command("CS_WEIGHT_TEST_CLEAR",
                               self.cmd_CS_WEIGHT_TEST_CLEAR,
                               desc=self.cmd_CS_WEIGHT_TEST_CLEAR_help)
        gcode.register_command("CS_WEIGHT_TEST_ZERO",
                               self.cmd_CS_WEIGHT_TEST_ZERO,
                               desc=self.cmd_CS_WEIGHT_TEST_ZERO_help)
        gcode.register_command("CS_WEIGHT_TEST_CHECK",
                               self.cmd_CS_WEIGHT_TEST_CHECK,
                               desc=self.cmd_CS_WEIGHT_TEST_CHECK_help)
        gcode.register_command("CS_WEIGHT_INFO",
                               self.cmd_CS_WEIGHT_INFO,
                               desc=self.cmd_CS_WEIGHT_INFO_help)

    cmd_CS_WEIGHT_SWITCH_help = "Switch the CS1237 chip in use (1-6)"

    def cmd_CS_WEIGHT_SWITCH(self, gcmd):
        chip_num = gcmd.get_int('CHIP', 1, minval=1, maxval=6)
        for num in (2, 3, 4, 5, 6):
            if chip_num == num and not getattr(
                    self.chip, "has_%s_chip" % _CHIP_WORDS[num]):
                raise gcmd.error("ERROR: %s chip not configured"
                                 % _CHIP_WORDS[num])
        self.current_chip = chip_num
        gcmd.respond_info("Switched to chip %d" % chip_num)

    def cmd_WEIGHTING_CONFIG_READ(self, gcmd):
        (mcu, oid, _, _, _, config_cmd,
         _, _, _, _) = self.chip.get_current_chip_params()
        # B-108: the CELL firmware reads the settings without waiting for a
        # fresh sample, so about 4 reads in 100 come back as garbage. A wrong
        # read does not repeat: read twice, a third time when they differ,
        # and show the value two reads agree on.
        reads = [config_cmd.send([oid])['config'],
                 config_cmd.send([oid])['config']]
        if reads[0] != reads[1]:
            reads.append(config_cmd.send([oid])['config'])
        config = reads[-1]
        for value in reads:
            if reads.count(value) >= 2:
                config = value
                break
        else:
            gcmd.respond_info("CS1237: three reads of the settings disagree"
                              " (%s), showing the last one"
                              % ", ".join("0x%x" % v for v in reads))
        gcmd.respond_info("Sensor config: 0x%x --- should be 0x%x"
                          % (config, CS1237_QUERY_RATES[USE_SPEED]))

    cmd_WEIGHTING_DEBUG_QUERY_help = "Obtain CS1237 measurement values"

    def cmd_WEIGHTING_DEBUG_QUERY(self, gcmd):
        (mcu, oid, end_cmd, _, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        cb = end_cmd.send([oid, 0, 0])
        d = cb['data']
        adc_bit = 8388607
        Vref = 2.5
        GAIN = 128
        cs1237_data = _raw32(d)
        zhengfu, read_data = _signed(cs1237_data)
        cs1237_v_128 = read_data * (Vref / GAIN) / adc_bit
        if zhengfu:
            gcmd.respond_info("Sensor data (-): %d / %d / %.6f(mV)"
                              % (cs1237_data, read_data, cs1237_v_128 * 1000))
        else:
            gcmd.respond_info("Sensor data (+): %d / %d / %.6f(mV)"
                              % (cs1237_data, read_data, cs1237_v_128 * 1000))

    def cmd_CS1237_WEIGHT_BEGIN(self, gcmd):
        (mcu, oid, _, begin_cmd, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        cb = begin_cmd.send([oid, CS1237_QUERY_RATES[USE_SPEED]])
        config = cb['config']
        if config != CS1237_QUERY_RATES[USE_SPEED]:
            # one more try before reporting
            cb = begin_cmd.send([oid, CS1237_QUERY_RATES[USE_SPEED]])
            config = cb['config']
        if config == CS1237_QUERY_RATES[USE_SPEED]:
            gcmd.respond_info("Sensor configured OK: 0x%x" % config)
        else:
            gcmd.respond_info("Sensor configuration FAILED: 0x%x" % config)

    def cmd_CS1237_ZERO_DEBUG(self, gcmd):
        (mcu, oid, _, _, update_cmd, _,
         zero_read_cmd, _, _, _) = self.chip.get_current_chip_params()
        update_cmd.send([oid])
        cb = zero_read_cmd.send([oid])
        d = cb['data']
        cs1237_data = _raw32(d)
        adc_bit = 8388607
        Vref = 2.5
        GAIN = 128
        zhengfu, read_data = _signed(cs1237_data)
        cs1237_v_128 = read_data * (Vref / GAIN) / adc_bit
        gcmd.respond_info("Zero data: %d / %.6f(mV)"
                          % (cs1237_data, cs1237_v_128 * 1000))

    def cmd_CS1237_TEST(self, gcmd):
        pass

    cmd_CS_WEIGHT_TEST_SETUP_help = "Test the setup_home function"

    def cmd_CS_WEIGHT_TEST_SETUP(self, gcmd):
        toolhead = self.printer.lookup_object('toolhead')
        print_time = toolhead.get_last_move_time()
        (mcu, oid, _, _, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        logging.info("CS1237:test setup_home - MCU: %s, OID: %s" % (mcu, oid))
        gcmd.respond_info("setup_home test done")

    cmd_CS_WEIGHT_TEST_CLEAR_help = "Test the clear_home function"

    def cmd_CS_WEIGHT_TEST_CLEAR(self, gcmd):
        (mcu, oid, _, _, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        logging.info("CS1237:test clear_home - MCU: %s, OID: %s" % (mcu, oid))
        gcmd.respond_info("clear_home test done")

    cmd_CS_WEIGHT_TEST_ZERO_help = "Test the zero_home function"

    def cmd_CS_WEIGHT_TEST_ZERO(self, gcmd):
        (mcu, oid, _, _, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        logging.info("CS1237:test zero_home - MCU: %s, OID: %s" % (mcu, oid))
        self.chip.zero_home()
        gcmd.respond_info("zero_home test done")

    cmd_CS_WEIGHT_TEST_CHECK_help = "Test the check_cs1237_zero function"

    def cmd_CS_WEIGHT_TEST_CHECK(self, gcmd):
        (mcu, oid, _, _, _, _,
         _, _, _, _) = self.chip.get_current_chip_params()
        logging.info("CS1237:test check_cs1237_zero - MCU: %s, OID: %s"
                     % (mcu, oid))
        self.chip.check_cs1237_zero()
        gcmd.respond_info("check_cs1237_zero test done")

    cmd_CS_WEIGHT_INFO_help = "Show the CS1237 chip in use"

    def cmd_CS_WEIGHT_INFO(self, gcmd):
        """Show the CS1237 chip in use"""
        chip_num = self.current_chip
        gcmd.respond_info("CS1237 chip in use: %d" % chip_num)
        gcmd.respond_info("Chip status:")
        gcmd.respond_info("Chip 1: %s"
                          % ("configured" if self.chip.mcu else "not configured"))
        for num in (2, 3, 4, 5, 6):
            has = getattr(self.chip, "has_%s_chip" % _CHIP_WORDS[num])
            gcmd.respond_info("Chip %d: %s"
                              % (num, "configured" if has else "not configured"))
        mcu = self.chip.get_mcu()
        gcmd.respond_info("Current chip MCU: %s" % mcu)
        num = _chip_index(self.chip, chip_num)
        if num is None:
            return
        dout = getattr(self.chip, "dout_params" + _sfx(num))
        sck = getattr(self.chip, "sck_params" + _sfx(num))
        gcmd.respond_info("DOUT pin: %s" % dout['pin'])
        gcmd.respond_info("SCLK pin: %s" % sck['pin'])


class CS1237:
    def __init__(self, config, calibration=None):
        logging.info("CS1237:V0.0.1")
        self.printer = config.get_printer()
        self.config = config
        self.name = config.get_name().split()[-1]
        logging.info("CS1237:weight_name: %s" % self.name)
        self.command = CS1237Command(config, self)
        self.calibration = calibration
        dout_pin = config.get('dout_pin')
        sclk_pin = config.get('sclk_pin')
        if not dout_pin or not sclk_pin:
            raise config.error(
                "CS1237 requires dout_pin and sclk_pin for first chip")
        self.voltage = config.getfloat('voltage', 4.95, minval=4.93)
        self.delta_v = config.getfloat('delta_v', 0.1, minval=0.0001)
        self.delta_v_o = config.getfloat('delta_v_o', 0.1, minval=0.0001)
        self.align_chip = config.getfloat('align_chip', 5, minval=0.0001)
        self.adc_voltage_diff = int(self.delta_v * 1000)
        self.adc_voltage_diff_o = int(self.delta_v_o * 1000)
        logging.info("CS1237:adc_voltage_diff: %s" % self.adc_voltage_diff)
        logging.info("CS1237:adc_voltage_diff_o: %s"
                     % self.adc_voltage_diff_o)
        ppins = self.printer.lookup_object('pins')
        self._setup_chip(1, ppins, dout_pin, sclk_pin)
        for num in (2, 3, 4, 5, 6):
            dout_pin_n = config.get('dout_pin%d' % num, None)
            sclk_pin_n = config.get('sclk_pin%d' % num, None)
            flag = "has_%s_chip" % _CHIP_WORDS[num]
            if dout_pin_n is not None and sclk_pin_n is not None:
                self._setup_chip(num, ppins, dout_pin_n, sclk_pin_n)
                setattr(self, flag, True)
            else:
                setattr(self, flag, False)
                logging.info("CS1237: %s chip not configured"
                             % _CHIP_TITLES[num])
        self.query_cs1237_status = None
        self.query_cs1237_cmd = None
        self.cs1237_setup_home_cmd = None
        self.query_cs1237_home_state_cmd = None
        self.printer.register_event_handler("klippy:ready",
                                            self._handle_ready)
        self.mcu.register_config_callback(self._build_config)
        for num in (2, 3, 4, 5, 6):
            if getattr(self, "has_%s_chip" % _CHIP_WORDS[num]):
                self.printer.register_event_handler(
                    "klippy:ready", getattr(self, "_handle_ready%d" % num))
                getattr(self, "mcu%d" % num).register_config_callback(
                    getattr(self, "_build_config%d" % num))
        logging.info("CS1237:init")

    def _setup_chip(self, num, ppins, dout_pin, sclk_pin):
        s = _sfx(num)
        dout_params = ppins.lookup_pin(dout_pin)
        setattr(self, "dout_params" + s, dout_params)
        sck_params = ppins.lookup_pin(sclk_pin)
        setattr(self, "sck_params" + s, sck_params)
        mcu = dout_params['chip']
        setattr(self, "mcu" + s, mcu)
        oid = mcu.create_oid()
        setattr(self, "oid" + s, oid)
        logging.info("CS1237:DOUT%d: %s" % (num, dout_params))
        logging.info("CS1237:SCLK%d: %s" % (num, sck_params))
        logging.info("CS1237:MCU%d: %s" % (num, mcu))
        logging.info("CS1237:OID%d: %s" % (num, oid))

    def get_current_chip_params(self):
        num = _chip_index(self, self.command.current_chip)
        if num is None:
            logging.warning(
                "CS1237: Requested chip %d not available, using chip 1"
                % self.command.current_chip)
            self.command.current_chip = 1
            num = 1
        s = _sfx(num)
        return (getattr(self, "mcu" + s), getattr(self, "oid" + s),
                getattr(self, "query_cs1237_end_cmd" + s),
                getattr(self, "query_cs1237_begin_cmd" + s),
                getattr(self, "query_cs1237_update_cmd" + s),
                getattr(self, "query_cs1237_config_read_cmd" + s),
                getattr(self, "query_cs1237_zero_read_cmd" + s),
                getattr(self, "query_cs1237_cmd" + s),
                getattr(self, "cs1237_setup_home_cmd" + s),
                getattr(self, "query_cs1237_home_state_cmd" + s))

    def _ready(self, num):
        s = _sfx(num)
        cb = getattr(self, "query_cs1237_begin_cmd" + s).send(
            [getattr(self, "oid" + s), CS1237_QUERY_RATES[USE_SPEED]])
        config = cb['config']
        if config == CS1237_QUERY_RATES[USE_SPEED]:
            logging.info("CS1237:WEIGHT%d----sensor configured OK: 0x%x"
                         % (num, config))
        else:
            logging.info("CS1237:WEIGHT%d----sensor configuration FAILED: 0x%x"
                         % (num, config))

    def _handle_ready(self):
        self._ready(1)

    def _handle_ready2(self):
        self._ready(2)

    def _handle_ready3(self):
        self._ready(3)

    def _handle_ready4(self):
        self._ready(4)

    def _handle_ready5(self):
        self._ready(5)

    def _handle_ready6(self):
        self._ready(6)

    def _build(self, num):
        s = _sfx(num)
        mcu = getattr(self, "mcu" + s)
        oid = getattr(self, "oid" + s)
        cmdqueue = mcu.alloc_command_queue()
        mcu.add_config_cmd(
            "config_cs1237 oid=%d dout_pin=%s sclk_pin=%s"
            % (oid, getattr(self, "dout_params" + s)['pin'],
               getattr(self, "sck_params" + s)['pin']))
        setattr(self, "query_cs1237_cmd" + s, mcu.lookup_command(
            "query_cs1237 oid=%c rest_ticks=%u", cq=cmdqueue))
        setattr(self, "cs1237_setup_home_cmd" + s, mcu.lookup_command(
            "cs1237_setup_home oid=%c clock=%u threshold=%u trsync_oid=%c"
            " trigger_reason=%c error_reason=%c filter=%u", cq=cmdqueue))
        setattr(self, "query_cs1237_home_state_cmd" + s,
                mcu.lookup_query_command(
                    "query_cs1237_home_state oid=%c",
                    "cs1237_home_state oid=%c homing=%c trigger_clock=%u",
                    oid=oid, cq=cmdqueue))
        setattr(self, "query_cs1237_end_cmd" + s, mcu.lookup_query_command(
            "query_cs1237_read oid=%c reg=%u read_len=%u",
            "query_cs1237_data oid=%c data=%*s", oid))
        setattr(self, "query_cs1237_begin_cmd" + s, mcu.lookup_query_command(
            "query_cs1237_begin oid=%c config=%u",
            "query_cs1237_begin_read oid=%c config=%u", oid))
        setattr(self, "query_cs1237_update_cmd" + s,
                mcu.lookup_query_command(
                    "query_cs1237_zero oid=%c",
                    "query_cs1237_zero_read oid=%c data=%*s", oid))
        setattr(self, "query_cs1237_config_read_cmd" + s,
                mcu.lookup_query_command(
                    "query_cs1237_config_r oid=%c",
                    "query_cs1237_zero_config_read oid=%c config=%u", oid))
        setattr(self, "query_cs1237_zero_read_cmd" + s,
                mcu.lookup_query_command(
                    "query_cs1237_zero_read_only oid=%c",
                    "query_cs1237_zero_read_o oid=%c data=%*s", oid))
        logging.info("CS1237:build_config%d" % num)

    def _build_config(self):
        self._build(1)

    def _build_config2(self):
        self._build(2)

    def _build_config3(self):
        self._build(3)

    def _build_config4(self):
        self._build(4)

    def _build_config5(self):
        self._build(5)

    def _build_config6(self):
        self._build(6)

    def get_mcu(self):
        num = _chip_index(self, self.command.current_chip)
        if num is not None:
            return getattr(self, "mcu" + _sfx(num))
        logging.warning(
            "CS1237: Requested chip %d not available, using chip 1"
            % self.command.current_chip)
        self.command.current_chip = 1
        return self.mcu

    def _threshold(self):
        # fine threshold for the chip named by align_chip, else the coarse one
        if self.command.current_chip == self.align_chip:
            return self.adc_voltage_diff_o
        return self.adc_voltage_diff

    def setup_home(self, print_time, trsync_oid, hit_reason, err_reason,
                   rest_time):
        (mcu, oid, _, _, _, _, _, query_cmd, setup_home_cmd,
         _) = self.get_current_chip_params()
        adc_voltage_diff = self._threshold()
        clock = mcu.print_time_to_clock(print_time)
        rest_ticks = mcu.print_time_to_clock(print_time + rest_time) - clock
        query_cmd.send([oid, rest_ticks])
        setup_home_cmd.send([oid, clock, adc_voltage_diff, trsync_oid,
                             hit_reason, err_reason, 1])
        logging.info("CS1237:SETUP_HOME:%.4f" % adc_voltage_diff)

    def clear_home(self):
        adc_voltage_diff = self._threshold()
        (mcu, oid, _, _, _, _, _, query_cmd, setup_home_cmd,
         home_state_cmd) = self.get_current_chip_params()
        setup_home_cmd.send([oid, 0, 0, 0, 0, 0, 0])
        if mcu.is_fileoutput():
            return 0.
        params = home_state_cmd.send([oid])
        tclock = mcu.clock32_to_clock64(params['trigger_clock'])
        query_cmd.send([oid, 0])
        logging.info("CS1237:CLEAR_HOME:%.4f" % adc_voltage_diff)
        return mcu.clock_to_print_time(tclock)

    def zero_home(self):
        (mcu, oid, _, _, update_cmd, _,
         _, _, _, _) = self.get_current_chip_params()
        bak = update_cmd.send([oid])
        d = bak['data']
        cs1237_data = _raw32(d)
        zhengfu, read_data = _signed(cs1237_data)
        adc_bit = 8388607
        Vref = 2.5
        GAIN = 128
        cs1237_v_128 = read_data * (Vref / GAIN) / adc_bit
        logging.info("CS1237:ZERO:%.3f" % (cs1237_v_128 * 1000))

    def check_cs1237_zero(self):
        toolhead = self.printer.lookup_object('toolhead')
        (mcu, oid, end_cmd, _, update_cmd, _,
         zero_read_cmd, _, _, _) = self.get_current_chip_params()
        retry_count = 0
        out_count = 0
        while 1:
            retry_count += 1
            bk = zero_read_cmd.send([oid])
            cs1237_zero = _raw32(bk['data'])
            cb1 = end_cmd.send([oid, 0, 0])
            cs1237_data = _raw32(cb1['data'])
            if cs1237_data > cs1237_zero:
                res = cs1237_data - cs1237_zero
            else:
                res = cs1237_zero - cs1237_data
            if retry_count > 1024:
                return
            if res > 0.05:
                out_count += 1
                if out_count > 5:
                    bak = update_cmd.send([oid])
                    out_count = 0
                    toolhead.dwell(0.05)
            else:
                return


def load_config_prefix(config):
    return CS1237(config)
