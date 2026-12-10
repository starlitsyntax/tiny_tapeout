# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

# SPDX-License-Identifier: Apache-2.0
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge


@cocotb.test()
async def test_vga_sync(dut):
    clock = Clock(dut.clk, 40, unit="ns")  # ~25 MHz
    cocotb.start_soon(clock.start())

    dut.ena.value = 1
    dut.ui_in.value = 0b11  # tile mode + color cycling
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    # uo_out = {hsync, B0, G0, R0, vsync, B1, G1, R1}
    hs_seen, vs_seen, color_seen = set(), set(), False
    for _ in range(800 * 525 + 100):  # one full frame
        await RisingEdge(dut.clk)
        v = dut.uo_out.value
        if not v.is_resolvable:
            continue
        v = int(v)
        hs_seen.add((v >> 7) & 1)
        vs_seen.add((v >> 3) & 1)
        if v & 0b01110111:
            color_seen = True

    assert hs_seen == {0, 1}, "hsync never toggled"
    assert vs_seen == {0, 1}, "vsync never toggled"
    assert color_seen, "no pixels were ever drawn"
