# Resource and I/O diagnostic traces

These opt-in diagnostics record metadata only, not resource or texture payloads.
They are intended to correlate resource-lifetime events with disc and graphics
I/O. Normal launches do not enable the traces.

## Capture

Use the packaged `Launch_Resource_Trace.cmd`, which sets
`WCW_RESOURCE_TRACE=1` for that run and moves existing trace files to
random-suffix `.bak` names rather than deleting them. Alternatively set that
environment variable manually before starting the executable. All values are
snapshots; the logger never changes guest state. Enabled tracing incurs file I/O.

Two CSV files are written beside the launcher:

* `wcw-resource-trace.csv`: eight resource-function/block observations,
  including PC, return address, arguments, V0, S0, S1, the pointer at guest
  0x80091C80, and a decimal frame counter.
* `wcw-resource-io-trace.csv`: runtime device/store events, in append order.
  Columns: `event,frame,pc,func,a,b,c,d,e,f,g,h`.
  Frame is decimal; PC, function and the eight event fields are hexadecimal.
  Unused fields are zero. An LBA of FFFFFFFF indicates an unknown/-1 LBA;
  a GP0 command source address of FFFFFFFF indicates no RAM command source.

The two traces use the same runtime frame counter. Their order is exact within
each file; there is no shared sub-frame sequence between files.

| Event | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| CD_SECTOR | LBA | backing read status (0 no data, 1 cooked, 2 raw) | data delivered | sector bytes | CD mode | XA file | XA channel | XA submode |
| CD_DMA_BEGIN | DMA sequence (low 32 bits) | RAM destination | requested words | last observed LBA | sector bytes | read position | CHCR | sector available |
| CD_DMA_END | DMA sequence (low 32 bits) | initial RAM address | final RAM cursor | moved words | last observed LBA | read position | completed | requested words |
| CD_HOST_DMA | supplied LBA | RAM destination | bytes | — | — | — | — | — |
| VRAM_UPLOAD_BEGIN | X | Y | width | height | GP0 header source | S2 snapshot | A1 snapshot | RA snapshot |
| VRAM_UPLOAD_END | X | Y | width | height | GP0 header source | — | — | — |
| VRAM_READ_BEGIN | X | Y | width | height | GP0 header source | — | — | — |
| VRAM_READ_END | X | Y | width | height | — | — | — | — |
| VRAM_COPY | source X | source Y | destination X | destination Y | width | height | GP0 header source | — |
| CALLBACK_STORE | physical RAM address | store width in bytes | store value | previous 32-bit pointer value | DMA execution depth | host store depth | — | — |

VRAM coordinates and widths are in 16-bit VRAM words, not expanded RGBA texels.
The GPU source is the command-header location, not proof of the texture payload
address. Register snapshots are clues only. GP0 trace end events indicate
completed uploads/readbacks; a reset or aborted transfer can have only a begin
event. CD LBA snapshots at DMA boundaries may refer to read-ahead sectors, so they
must not be treated as an exact mapping for every DMA word. The sector hook
covers data/XA streaming, not separate CDDA playback. Callback stores are
observed in the regular 8/16/32-bit physical main-RAM write paths; the previous
pointer is logged immediately before the store. The callback pointer is a
research target, not a confirmed filename or resource handle.

## Verification

The Windows workflow applies the runtime patch against the pinned framework,
installs the resource hooks, compiles the standalone trace smoke test, then
builds the executable. The test runs the emitters in fresh temporary directories,
verifies tracing stays disabled unless the value is exactly 1, checks both CSV
schemas and all eight hook addresses, and verifies idempotence and rejection
of mismatched sources. Gameplay capture remains a separate validation step.

For additional local device-level regression testing, run
`python tools/test_resource_io_device_hooks.py <patched-framework> gcc`.
This uses the pinned framework's own GPU and memory regression harnesses on
the production runtime source (with synthetic commands and renderer stubs).
It checks completed and aborted uploads, VRAM copies and readbacks; verifies
the 8/16/32-bit callback stores including RAM aliases and excludes adjacent
stores; checks raw/cooked/unavailable sector backing, DMA start/completion and
cancellation, and a host DMA copy; and compares observed results with tracing
enabled and disabled. It does not run the commercial game or prove visual correctness.

## Analyze a gameplay capture

Keep both CSV files from the **same run**. From a checkout of this repository,
run the following (adjust the two log paths if the capture is elsewhere):

```bat
python tools/analyze_resource_trace.py --resource wcw-resource-trace.csv --io wcw-resource-io-trace.csv --filelist Filelist.txt --json resource-summary.json --frames resource-frames.csv
```

No game binary, assets, or Python packages are needed. The JSON report contains
counts for each resource PC and I/O event, backing-read/delivery status, CD DMA
and host-copy byte totals, VRAM transfer rectangle sizes in 16-bit words,
callback store widths, paired/incomplete/unpaired transfers and bounded examples
of each status. The frame CSV contains the resource PCs, I/O event counts,
root-file observations and candidates, and resource-hook callback snapshots for
each observed frame. Count fields in the frame CSV are JSON dictionaries.

The optional `--filelist` accepts the repository's expanded disc index or a
standalone `disc_root.csv`. A logical sector maps to a root extent using
`ceil(size_bytes / 2048)`; unmapped LBAs may belong to excluded files, gaps or
other disc data. DMA/host roots label only logged LBA observations, not all
transferred bytes. The summary includes partial DMA byte counts reported by
end events; do not add host and device bytes as a unique-byte total. Frames
are aligned without assigning an order across the two streams.

The analyzer rejects malformed rows and decreasing frame counters. It warns
about duplicate headers (from older builds) and empty logs. A frame counter
alone cannot detect all concatenated sessions; the launcher backups should
therefore be kept separate. Unpaired begins can indicate resets, interruption,
or capture boundaries rather than a failed game operation.

Run the offline regression suite with:

```bat
python tools/test_resource_trace_analysis.py
```

The optional device-level regression suite above also feeds real runtime
harness I/O rows through the analyzer, without claiming that synthetic commands
are gameplay captures.
