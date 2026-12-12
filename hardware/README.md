# hardware

The physical pendant: industrial design, enclosure, electronics, and parts.
Owned by the Industrial Design partner; agents may add notes and READMEs here
but never modify or delete CAD files, drawings, or images (`../AGENTS.md`).

The electrical interface the hardware must offer is fixed by the device
protocol (`../docs/protocol.md`): a microphone and a speaker or haptic motor
over I2S/GPIO, a button, Wi-Fi, and optionally an LED, a camera, or a display,
each announced in the device's `caps`.

Suggested layout as work arrives (create a folder when its first file does,
and list it here):

| Folder | For |
| --- | --- |
| form/ | Sketches, mood boards, form studies, renders |
| cad/ | Enclosure CAD (STEP for exchange; native files alongside) |
| electronics/ | Board choice, wiring, battery, parts list with prices |
| prototypes/ | Photos and notes per physical prototype |

Large binary files are marked binary in `../.gitattributes`. If CAD files
grow past a few tens of MB, move them to Git LFS.
