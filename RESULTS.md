# GX12 label rendering

Median elapsed microseconds from 60 samples per cell. See timing.csv for p95 and per-sweep medians.

|Scene|9.6.1|Master|CPU mapping|Mapping + packed A4|
|---|---:|---:|---:|---:|
|Solid fill|4582.0|4508.5|4541.5|4542.0|
|Opaque boxes|7746.0|7514.0|7583.5|7553.5|
|Opaque labels|26472.5|29847.0|27097.5|24694.5|
|Translucent rows|30814.5|33977.0|31369.0|28897.5|
|Rounded translucent|40005.5|43551.5|40952.0|38522.0|
|Single row|5022.5|5615.5|5158.0|4866.5|
|Changing label|4943.0|5140.0|4924.5|4770.5|
|No damage|21.0|15.0|15.0|15.0|

The CPU mapping change alone recovered 2.75 ms in the opaque label scene. The packed A4 optimization is an additional improvement. Its benefit depends on bitmap format and stride. The builds differ in code layout, so small shifts may reflect placement. No panel, GPU, or production UI was timed.

Compared with stock master the BIN grew by 384 bytes for mapping alone and 480 bytes for both changes. ELF .data and .bss stayed at 1476 and 132200 bytes. See mixer.csv for control and render intervals. Both firmware updates verified loader CRC 45b132c7 and application CRC after reboot.
