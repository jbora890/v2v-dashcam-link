# Context Aware Reasoning for V2V Communication Using Agentic AI

**V2V Dashcam Link** lets two or three vehicles exchange observations from recorded video. Each receiver uses road context, timing and camera evidence to decide which hazards to show its driver. Positions are simulated.

The [project report (Word)](CONTEXT-AWARE%20REASONING%20FOR%20VEHICLE-TO-VEHICLE%20COMMUNICATION%20USING%20AGENTIC%20AI.docx) describes the system and its evaluation. The [24-slide presentation](CONTEXT-AWARE%20REASONING%20FOR%20VEHICLE-TO-VEHICLE%20COMMUNICATION%20USING%20AGENTIC%20AI.pptx) includes the camera detection results and individual model scores. The [22-slide presentation](V2V_Final_Presentation.pptx) explains the hazard-reporting rules and simulator warning thresholds.

[Read the 40-page study guide](Context_Aware_Reasoning_for_V2V_Communication_Using_Agentic_AI.pdf) for the architecture, examples from **data1_3veh**, agent rules, evaluation and proposed hardware designs. Download the PDF to access the four CSV attachments.

[External detection evaluation](Evaluation/External_Detection_Results.pdf) covers **2,133 images from three public datasets**. See the [score table](Evaluation/external_scores.csv) or [reproduction instructions](#external-detection-evaluation) for the exact splits and scoring method.

## Start the player

Use Git LFS to download the Windows player and video sets. After cloning, run `git lfs pull` from the project root. See [Windows setup and commands](#run-in-vs-code-on-windows) for the Python environment.

Double-click **V2V Dashcam Link.exe** on Windows or run `.venv\Scripts\python.exe video_link.py`. One player supports both two and three vehicles. Every recording is checked for vehicles, pedestrians and potholes.

## Choose a video set

Select the vehicle count, then choose a folder in **Video set**. The player assigns each recording by its V1, V2 or V3 filename. You can still change one camera using its dropdown or **Choose video…**. Confirm the simulated road settings separately.

| Mode | Video set | Recordings | Suggested demo setting |
| --- | --- | --- | --- |
| 3 vehicles | [data1_3veh](Videos/data1_3veh) | Photographic series, 40 seconds | 40 s crossing · opposite directions |
| 3 vehicles | [data2_3veh](Videos/data2_3veh) | The three 40-second videos with (1) in their names | 40 s crossing · opposite directions |
| 2 vehicles | [data3_2veh](Videos/data3_2veh) | Steady pair, 10 seconds | V2 follows V1 in the same lane |
| 2 vehicles | [Ford_SameRoad](Videos/Ford_SameRoad) | Michigan dashcams, 40 seconds | Unknown road relationship for review |

Click **Play**, **Host session** or **Join session** to start scanning. The first scan can take several minutes per recording. Only cameras assigned to this laptop are scanned. Cancel returns to setup and keeps completed scans cached. With **Unknown road relationship** selected, two-vehicle sessions exchange reports without driver warnings.

To add a set, put one video per camera into a new subfolder of `Videos` beside the player. Use names such as `V1.mp4`, `V2_Follower.mp4` and, for three vehicles, `V3_Opposite.mp4`. Return to Setup or reopen the player to refresh the lists. Incomplete sets and folders with duplicate camera numbers remain available through the individual video lists. If you copy only the executable, the three bundled examples and **Choose video…** still work.

## Try three vehicles on one laptop

1. Click **3 vehicles**. Keep **One laptop · V1 + V2 + V3** selected.
2. To follow the study guide, select **data1_3veh** and **40 s crossing · opposite directions**. Leave **Pedestrians affect all lanes** and **Match reports** enabled.
3. Click **Play all three videos**. Watch V1's pothole near 9.79 s. V2 follows the affected lane and V3 approaches in the other lane. At 16.75 s, compare their decisions for a pedestrian.
4. Press **Space** to pause or resume. Open **Review → Alert history** to see each route, score, delivery status and decision. Select a row for the reason and simulated distance. **Export CSV** saves the current view. **Setup → 2 vehicles** returns to the original pair mode.

The guide's **data1_3veh** replay sent 28 reports to two peers each. All 56 deliveries were acknowledged. Recipients chose **WARN** 14 times and **MONITOR** 42 times. These are decisions in a local replay. They do not measure detection accuracy or radio range.

For a quick check without an initial scan, use the bundled **Damaged road**, **Crossing** and **Highway** clips with **V2 follows V1 · V3 oncoming**.

### See two reports become one driver warning

1. In **3 vehicles**, select `Videos / V1.mp4` for V1, `Videos / V2.mp4` for V2 and **Highway** for V3. Select **V3 follows V1 and V2** and leave **Match reports** checked.
2. Play from the beginning. Around 8 s, watch V3's banner for **V1 + V2**.
3. Open **Review → Alert history**. In the example on page 20 of the study guide, V2 → V3 at 7.79 s produced **WARN**, then V1 → V3 at 7.96 s produced **MERGED**. V3 issued one pedestrian warning.

This example uses a separate highway recording as V3. The two pedestrian reports fall within the demo's matching limits. That result cannot establish that the cameras saw the same physical person.

### How the three-vehicle demo works

Each received report identifies the sender from the receiving driver's perspective at the time of the report. For example, V2 can see **From V1 · ahead · same lane** or **From V3 · ahead-right · other lane**. The direction describes the reporting camera. The hazard has its own location. These labels also appear in Alert history and the CSV export. For parallel lanes on the same simulated road, lane numbers increase to the right when facing the road's positive axis (north on a north–south road, east on an east–west road). For crossing roads the player uses the simulated positions and the receiver's heading. In two-vehicle mode the road relationship selected in Setup supplies the label. Select which car is on the left or right if you know the lane arrangement.

The cameras supply object detections. The road model supplies assumed positions. The three bundled clips show different roads. For a meaningful comparison of views, use time-aligned recordings and set the simulated routes to fit the scene. The player does not extract GPS, lane, heading or object distance from video.

| Setting | Meaning |
| --- | --- |
| Road and lane | Road A and B are separate. Use the same lane number (1–99) for vehicles sharing a lane. |
| Heading and start | Choose North, South, East or West, or enter a bearing from 0 to 359 degrees clockwise from north. Start is signed metres along a straight road through a shared origin. North and east increase the coordinate. South and west decrease it. |
| Speed and braking | Metres per second. Leave braking blank for constant speed, or set a video time when the vehicle begins slowing to a stop over four seconds. |
| Sight | Assumed distance in metres from the camera to the reported hazard, applied to every detection. A fixed estimate can incorrectly group or separate hazards. |
| Radio range | Only connected recipients within this simulated distance at the event time get a report. Range uses the two-dimensional positions and ignores lane width. |
| Pedestrians affect all lanes | When checked, a pedestrian report applies across lanes on the same road axis, including traffic heading the other way. |
| Match reports | Enables comparison of independent camera reports at the receiver. Uncheck to review decisions separately. |

An **ACK** confirms that a recipient processed the message. **Out of range** on a sender's row means it detected a hazard when that peer was too far away to receive the report. Each recipient decides for itself. **IGNORE** covers a different road or a location already passed. **MONITOR** covers another affected lane on the same road, an uncertain direction, a nearby crossing reported just behind the receiver by an oncoming camera, ordinary closing motion, insufficient evidence, a low score or old information. **WARN** requires a relevant location ahead, compatible camera evidence, a score of at least 60% and an age bound of at most one second. An accepted warning stays eligible for display for five seconds on the receiver clock, even while playback is paused. It clears earlier if the vehicle reaches the estimated hazard location.

The three-vehicle driver panel shows the latest fresh **MONITOR** decision and its reason in the normal panel colour for up to two seconds. An active **WARN** takes priority and uses the amber banner.

With matching enabled, the receiver looks for a single fresh report from a different camera with the same hazard class, road and affected lane within 8 m and 2 s. Vehicle reports must also agree on direction. A **MERGED** report supports an existing warning without triggering it again. Two weak reports cannot trigger a warning. If one is strong enough, the receiver can warn once and show both sources. Ambiguous matches stay separate for review. These are experimental rules for recorded footage.

### Use two or three laptops

Use the upgraded player in **3 vehicles** mode on each laptop connected to the same trusted Wi-Fi. Use different videos on all cameras. V1 coordinates playback and relays addressed UDP reports and acknowledgments on port 50110. Videos stay on the laptop that opens them. Enter the Wi-Fi IPv4 address shown by V1 on each joining laptop.

| Laptops | First laptop | Second laptop | Third laptop |
| --- | --- | --- | --- |
| Two | Host · V1 + V2 | Join · V3 | — |
| Two | Host · V1 | Join · V2 + V3 | — |
| Three | Host · V1 | Join · V2 | Join · V3 |

Click **Host session** first, then **Join session** on each guest. Press **Play** on V1 once another vehicle connects. V3 can join at the current video time or leave while V1 and V2 continue. Keep the V1 host open. This local demonstration uses a different protocol from **2 vehicles** mode. The session logs are stored in `03_Detection_Reports/VideoLink/fleet-*.jsonl`.

## Two-vehicle mode

### See V2 decide whether to warn its driver

1. Choose **2 vehicles → One laptop**. Open [ALL_obs.mp4](Videos/ALL_obs.mp4) for V1 and choose **Highway** for V2.
2. Set **V2 follows V1 in the same lane** and click **Play both videos**.
3. Open **Review → Alert history**. Select a pedestrian report and compare V1's evidence with V2's decision. **Route** shows which vehicle sent the report and **Agent** shows the receiver's response.
4. Return to **Setup** and replay with **Separate roads**. V2 now chooses **IGNORE**. With **Unknown road relationship**, V2 keeps reports for review without a driver warning.

The videos are independent recordings. The setting supplies a hypothetical road relationship. Matching track numbers or video times alone cannot establish that two cameras saw the same hazard.

### Receiver decisions

Each vehicle runs the same [rule-based agent](05_Agentic_Reasoning/video_relevance.py) on its own incoming reports. **Delivered** means the receiver acknowledged a report. The acknowledgment also returns the receiver's decision. Only a local **WARN** decision can activate that vehicle's driver banner.

| Decision | What the receiver does | Example |
| --- | --- | --- |
| **WARN** | Shows a temporary amber driver banner | The vehicle ahead reports a pedestrian entering the path, rapid vehicle approach or a pothole with sufficient evidence. |
| **MONITOR** | Keeps the report for review without a banner | The hazard is in another lane, the route is unknown, the sender is behind, the score is low or the evidence is uncertain. |
| **IGNORE** | Excludes the report from driver warnings and keeps a delivery record | The vehicles are on separate roads. |

Each active warning includes a suggested driver action. For an approaching vehicle, the banner reads “Check traffic ahead. Leave room to slow down.” For a possible pothole, it reads “Check the road surface. Slow down if safe.” The driver can revisit the suggestion under **Review → Alert history** after the banner clears. CSV exports include it in the `driver_advisory` column. The prototype displays these suggestions during video playback. The driver remains in control.

For this prototype, **WARN** requires a sender ahead in the same lane, a detector score of at least 60%, a compatible trigger and bounding box, and a report age bound of at most one second. A vehicle growing larger in the sender's view without the rapid approach evidence receives **MONITOR**. In different lanes, vehicle and pedestrian reports receive **MONITOR**. The receiver uses its own echoed heartbeat to bound report age. It rejects reports older than two seconds. The score is a detector output and these settings have not been calibrated for driving.

Each accepted warning expires five seconds after the receiver approves it. Duplicate packets keep the original expiry. A second pothole report while a pothole warning is active receives **MONITOR**. In both playback modes, a higher-priority warning interrupts immediately. Pedestrians take priority over vehicles, then potholes. Equal-priority warnings are shown in arrival order while their own five-second timers are still running. Review retains each decision until replay or setup.

### Try the bundled clips

1. Choose **One laptop**, set **V2 follows V1 in the same lane** and click **Play both videos**. The default videos are **Damaged road** for Vehicle 1 and **Crossing** for Vehicle 2. Each vehicle has its own local UDP socket.
2. Press **Space** near 6.3 seconds. On **Damaged road**, frame 152 has detections in all three categories. The distant traffic and people do not meet the forward warning rules. The potholes do.
3. Read **In view** for counts in the current frame. Green boxes mark observations. Amber boxes mark tracks that triggered a camera report. The separate amber driver banner shows a current warning approved by the receiver. The number after # identifies the object within that video.
4. Read **V1 → V2** for reports sent by Vehicle 1 to Vehicle 2. **V2 → V1** is the return direction. Each row shows the latest report and cumulative counts by class. Use **Setup** or **Esc** to return to video selection.

On **Damaged road**, watch the white van near the end. Vehicle 1 sends **Approaching vehicle #116** at frame 226 (9.38 seconds). The amber box stays visible through frame 240.

## Review a warning or a missed alert

Click **Review** above the video. Opening it on Vehicle 1 pauses playback. On Vehicle 2 it captures a snapshot while the host keeps control. **Refresh** takes a new snapshot. Close the review with **Esc** and use **Play** to continue.

- **Alert history** lists each initial report and each update in the current replay, newest first by video time. Select a row to see the sender, receiver, trigger frame, detector score, decision reason and delivery status. Retries do not add rows. Delivery totals count messages while the class totals count distinct tracks.
- **In view** explains what happened to each tracked object in the current frame. **Monitoring** means the conditions for an alert have not yet been met. **Alerted** means that track already triggered a warning. The score is the detector’s confidence in the object class, not a collision probability.
- The still image highlights the selected object. Dashed lines mark the usual forward area. Reviewing an older frame does not move either video or resend a warning. When using two laptops, only the local video is available for previews.
- **Export CSV** saves the selected table. Export before you click **Replay** or **Setup**. Alert history includes message IDs, attempt counts, acknowledgment time, receiver action and reason, road context and age bound at receipt. Both times are in milliseconds. The **In view** table contains the current frame's detections and reasons. Pixel coordinates refer to the original video.

## Test another recording

To reproduce the pothole warning in the Steady clips, select **2 vehicles → Video set → data3_2veh**. Select **V2 follows V1 in the same lane** and play from the start. In a local UDP replay, V2 displayed **Possible pothole** at 2.38 s (frame 58).

For real footage of two separate cars on the same Michigan road, import `Videos/Ford_SameRoad/V1.mp4` and `Videos/Ford_SameRoad/V2.mp4`. Both clips cover the same 40 seconds. Lane positions vary during the drive. [Footage source and timestamps](Videos/Ford_SameRoad/SOURCE.md)

Click **Choose video…** beside either vehicle. Choose an MP4 or another local video supported by OpenCV, wait for the scan to finish, then start the session. Each vehicle must choose a different recording. To try all three warning types from one sender, select [Evaluation/mixed-road-test.mp4](Evaluation/mixed-road-test.mp4) for Vehicle 1 and leave Vehicle 2 on **Crossing**.

The test file joins frames 90–135 of Highway, 90–150 of Crossing and 14–65 of Damaged road at 24 fps. These are separate scenes from the supplied videos. This checks import, detection and delivery in one file. It does not measure performance on an independent road.

The first scan runs locally before playback and can take longer than the video. Playback uses the saved boxes and makes warning decisions as frames play. The app keeps the original file where you chose it and saves detections under `03_Detection_Reports/ImportedVideos` beside the app. Cache keys include the video contents, detector version and model files. Playback accepts recordings from 0.1 seconds to one hour and uses the file's reported frame rate. Short constant-frame-rate clips work best.

## Use two Windows laptops

1. Copy the **same updated V2V Dashcam Link.exe** into a writable folder on each laptop. Both sides must use the new camera protocol. Connect both laptops to the same Wi-Fi or hotspot.
2. On laptop 1 select **Vehicle 1 · Host**, choose a clip and select **V2 follows V1 in the same lane** in **This laptop’s context (demo)**. Click **Host session** and keep the address shown on screen.
3. On laptop 2 select **Vehicle 2 · Join**, choose a different clip, select the same road relationship, enter laptop 1’s Wi-Fi IPv4 address and click **Join session**. Each laptop uses its own selection for incoming reports.
4. Once **Connected** appears, click **Play** on laptop 1. It controls pause and replay for both screens. The shorter clip stops at its last frame and continues receiving alerts.

If the session stays on **Waiting**, check the host address and that the Wi-Fi allows devices to reach each other. The host uses UDP port 50110. On a trusted private network allow the app through Windows Firewall if prompted. Use **Setup** to select new videos.

## How a detection becomes a warning

The import scanner checks the full frame with both pothole models. The road-damage detector also checks a cropped view of the lower road to recover holes missed in the full frame. That pass requires a score of 0.40, compared with 0.25 for its full-frame pass and 0.60 for the second model. A candidate must have pavement-like colour in at least 40% of its neighbourhood, using the central road in the same frame as the reference. This suppresses many grass and shoulder boxes. Differently coloured pavement and occlusions can still cause misses. Overlapping candidates above 0.45 IoU retain the highest-scoring box.

Vehicles and people use the full-frame road-user model. A second model trained on Indian traffic can refine a vehicle label or supply a missed auto-rickshaw. Uncertain truck predictions with conflicting class evidence display as **vehicle**. Warnings require qualifying observations of the same track in two consecutive frames. Changes in vehicle subtype preserve its motion history. The usual forward region covers the central 35% to 65% of the image width with the object's bottom edge in the lower half. The pothole region widens toward the camera to cover damage near either wheel path. Vehicles approaching rapidly can qualify earlier.

| Object | Minimum warning score | Additional evidence |
| --- | --- | --- |
| Vehicle in the forward region | 0.50 | Box area grows by at least 10% over five frames, with both dimensions growing by at least 3%. Wide boxes along the bottom resembling the camera vehicle’s hood are excluded. |
| Vehicle higher in the frame | 0.50 | The box center is between 40% and 60% of image width. Its bottom is 25% to 50% down the image. The box spans at least 4% of image width and 10% of image height. Over five frames, area grows by at least 20%, both dimensions grow by at least 7%, and the bottom moves down by at least 10% of the current box height. |
| Pedestrian | 0.50 | The center is in the forward region, or a nearby person is moving into it from either side as described below. |
| Pothole | 0.40 | Presence in the forward region |

For a pedestrian entering from either side, the bottom of the box must be in the lower half of the image, and the box must span at least 25% of image height. At least 10% of its width must overlap the central region. Over five uninterrupted frame intervals the center must move inward by at least 1% of image width. The same two-frame confirmation rule applies. This lets a person stepping into the road qualify before the center of their box crosses the boundary. Camera motion can also move a box, so this remains an estimate.

A camera sends one initial report per qualifying track per replay. Multiple classes can trigger on the same frame. If the receiver is following the sender in the same lane, it requests stronger evidence during synchronization. After a weak initial report, two consecutive qualifying frames at 60% or higher allow one update. Vehicle updates also require rapid approach evidence in both frames. The receiver checks freshness, road context and evidence again. The original and update share an `event_id` and have separate `message_id` values and acknowledgments. The CSV field `is_update` identifies the second report. Run the updated player on both laptops to enable this feature.

These thresholds are prototype choices. Occlusion, shadows, changes in viewpoint and video overlays can cause errors. **Approaching vehicle** means the image shows apparent closing motion. This calculation cannot determine the vehicle’s exact direction, lane or collision risk. Each incoming warning describes the sender’s view and cannot establish the receiver’s distance to that hazard. Only synchronization messages, clip identifiers, hazard metadata and acknowledgments travel between laptops.

**How to verify delivery.** The app writes `03_Detection_Reports/VideoLink/vehicle-1.jsonl` and `vehicle-2.jsonl` beside the executable, one log per endpoint. Match a `sent` record with the same `message_id` in the other laptop’s `received` record and the sender’s `delivered` record. Replays receive fresh IDs. Two independent processes passed the localhost test. Physical Wi-Fi verification requires both laptops.

The sender retries a pending warning at 250 ms intervals for up to two seconds, using its own clock. The receiver checks freshness with its own echoed clock and acknowledges duplicate packets without repeating an alert. **ACK** measures the elapsed time from the first send to the acknowledgment, including retries and processing time. It cannot measure one-way network latency. **Unconfirmed** means no acknowledgment arrived before the deadline or the session ended. It does not establish whether the other laptop received the packet.

The original camera check matched three of three labeled vehicle boxes, two of two pedestrian boxes and six of seven pothole boxes across nine held-out frames. The guide includes the results and the missed detection on page 25. Run `camera-eval` to regenerate this small, region-specific check. The broader full-image evaluation below uses separate public data.

## Run in VS Code on Windows

When cloning this project from GitHub, install Git LFS and run `git lfs install` before `git clone`. If you already cloned it, run `git pull` and then `git lfs pull` in the project folder to download the Windows player and the video sets, including all three numbered folders in `Videos`.

Open a PowerShell terminal at the project root. Use the existing `.venv`. On a fresh checkout, create it with `py -3.13 -m venv .venv`, then run `.venv\Scripts\python.exe -m pip install -r requirements.txt`.

```powershell
.venv\Scripts\python.exe v2v_demo.py video-link
```

The original offline analysis and simulation tools are available separately.

```powershell
.venv\Scripts\python.exe v2v_demo.py video
.venv\Scripts\python.exe v2v_demo.py video --kind pedestrian
.venv\Scripts\python.exe v2v_demo.py video --kind pothole
.venv\Scripts\python.exe v2v_demo.py video Evaluation\mixed-road-test.mp4
.venv\Scripts\python.exe v2v_demo.py udp
.venv\Scripts\python.exe v2v_demo.py viewer
.venv\Scripts\python.exe v2v_demo.py evaluate
.venv\Scripts\python.exe v2v_demo.py camera-eval
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Use a positional path to analyze any recording. `--kind` only selects the bundled sample. Every run checks all three categories. `--output-dir` changes where video runs are saved. `--weights` overrides matching classes using a local YOLO model and keeps the other classes enabled. To rebuild the portable app in a separate Python 3.13 environment, install `pyinstaller opencv-python-headless pillow` there and run `python build_video_link.py` from that environment.

## Shared-road demo

**Space** plays or pauses, **1–3** change viewpoint, and **C** toggles the crest. **F1–F6** select slow vehicle, braking, stopped vehicle, pedestrian crossing, roadside pedestrian, or pothole. **V** resets the scene and toggles between local sensing and V2V. **R** resets, and **Esc** closes the viewer. For example, append `--scenario braking --local-only` to launch the braking baseline. The direct Step 11 command `.venv\Scripts\python.exe .\05_Shared_Environment\shared_road_v2v.py` opens the default slow-vehicle scene.

Each vehicle observes nearby objects through its simulated visibility. The hazard predictor interprets braking telemetry, projects pedestrian motion and attaches road positions. UDP reports carry a protocol version, a coordinate frame, units, timestamp, severity and confidence. The coordinator associates observations and proposes an action. The Safety Guardian checks the evidence, age, forward distance and lateral position. The HUD shows the current monitor or warning state, and the terminal records one approved warning per event per run.

For optional LLM proposals, run a local Ollama server with an installed model and append `--llm-model YOUR_MODEL` to the viewer command. The model receives only structured scene context. Its output can propose `MONITOR` or `WARN`. Invalid or unavailable replies fall back to rules, and the Safety Guardian still checks every proposal. [Ollama generation API](https://docs.ollama.com/api/generate)

## Read the results

| Workflow | What the output shows |
| --- | --- |
| Every video | Category-aware overlap tracking, apparent motion, track assessments and warnings for all three categories. The existing CSV column `vehicle_type` stores each detected object label. |
| Video cooperative CSV | Local hazards from the offline run. The actual exchange appears in the Dashcam Link JSONL logs. |
| UDP CSV and viewer | Three simulated vehicles exchange JSON datagrams on localhost. In the default scenario, peer evidence arrives at 0 seconds, the guardian warns at 4 seconds, and local sight corroborates at 5 seconds |
| Road evaluation | `road_evaluation_summary.csv`, `road_evaluation_ticks.csv` and `road_evaluation_udp.csv` compare 18 runs across six scenarios and three network modes |
| Camera evaluation | `camera_evaluation_summary.csv` and `camera_evaluation_errors.csv` score the tracking boxes against `Evaluation/camera_labels.json` |

The three `Class*.csv` files in `03_Detection_Reports/VideoIndex` are inputs for the bundled clips and Windows build. The camera evaluation uses the most recent tracking run or bundled index for each clip. Each offline run creates a new tracking directory. Scans, session logs, review exports and generated reports under `03_Detection_Reports` stay local.

The app runs `Models/road_users.onnx`, exported from Ultralytics' pretrained `yolo11n.pt` at 640 pixels, for vehicles and people. It also runs `Models/pothole_demo.onnx`, a third-party YOLO11n road-damage model exported by Rishabh Aryan, and selects its `Pothole` class. The latter model's SHA-256 is `508ee3e7fa3c36a61e5ab5103202543a1bd1bd87dc7bd1d4ec0ef38ef4f024ff`. [Model source and validation results](https://github.com/Rishabh-bgp/machine-learning-part-3)

`Models/indian_vehicles.onnx` is a 640-pixel ONNX export of IISc AIM’s pretrained UVH-26-MV-YOLOv11-S. Its classes include three-wheelers, SUVs, vans, trucks and buses. The app displays the three-wheeler class as **auto-rickshaw**. [Model card and weights](https://huggingface.co/iisc-aim/UVH-26) · [Export details and licenses](Models/indian_vehicles.LICENSE.txt)

For imported footage, `Models/pothole_roads.onnx` adds a single-class YOLOv8s detector trained by Peter Haddad. It is the published `best.onnx` from revision `da7747eea7abb4319a0f55961f31809a16c1b10a`, SHA-256 `91dd7de7a110c61314ea19a958fcc85c7b3461cc6d60d87fefc08b41ac6e32c5`. Choosing a previously imported video rebuilds its index once after this update. [Model card and weights](https://huggingface.co/peterhdd/pothole-detection-yolov8) · [Bundled license](Models/pothole_roads.LICENSE.txt)

The camera evaluation uses a small, manually labeled sample of the bundled videos. It scores one-to-one bounding box matches at IoU ≥ 0.5 in the central lower image region and reports separate calibration and held-out rows. The held-out sample contains three frames per class. Sparse vehicle labels allow two comparisons of track identity. Pothole and pedestrian samples do not support an ID-switch estimate. The sample measures the supplied clips. The video-only pothole results use image coordinates. The simulation reports potholes in the shared road's metre-based frame. The packet associator can match independent observations once their positions and headings are supplied in that common frame.

## External detection evaluation

The [benchmark script](Evaluation/external_detection.py) runs the same OpenCV detector branches as the import scanner, without fitting weights or changing thresholds. It scores full images before tracking, alert rules and networking. The [report](Evaluation/External_Detection_Results.pdf) includes the per-image counts, input hashes and size breakdown as attachments. Download it to access them.

To repeat the run, place these four files in a separate data folder. Retain the source archives and respect each dataset's terms.

| Local name | Source | Sample |
| --- | --- | --- |
| `bdd.zip` | [BDD100K validation JPEGs, Hirundo mirror](https://huggingface.co/datasets/hirundo-io/bdd100k-val/blob/0814ee5058ad4bbf0a0c4c7301d1720a95b289e4/bdd100k_val_hirundo.zip) | 1,000 of 10,000 validation frames |
| `bddlabels.json` | [BDD100K samples.json, dgural mirror](https://huggingface.co/datasets/dgural/bdd100k/blob/c2e7f266756bcd07b87f1a45a35937c8eac20241/samples.json) | Same frames, grouped vehicle and person boxes, including riders |
| `india.zip` | [RDD2022, Figshare v1](https://doi.org/10.6084/m9.figshare.21431547.v1), inner `RDD2022/India.zip` | 1,000 of 7,706 labeled training images, D40 only. The challenge test labels are unavailable. |
| `potholes.zip` | [Annotated Potholes Image Dataset, Kaggle v1](https://www.kaggle.com/datasets/chitholian/annotated-potholes-dataset/versions/1) | All 133 images listed under `test` in `splits.json` |

After installing project dependencies, replace the example data path and run from the project root.

```powershell
.venv\Scripts\python.exe -B Evaluation\external_detection.py --data C:\datasets\v2v
```

Results go to `03_Detection_Reports/External` by default. For the two 1,000-image samples, the script sorts basenames by SHA-256 of `v2v-eval-2026:` followed by the filename, then takes the first 1,000. It includes images with no target labels. The CSVs report proportions from 0 to 1. A match requires IoU ≥ 0.50 for precision, recall and F1. Average precision uses the scores that passed the application's thresholds. The datasets differ in labels and scene composition, so interpret each row separately. Prior exposure of the pretrained models to individual images is unknown.

## Earlier simulation-based LAN replay

Put the project and Python dependencies on both laptops. Connect them to the same Wi-Fi or hotspot and use `ipconfig` to read each Wi-Fi IPv4 address. On each laptop, set `$egoIp` to laptop 1's address and `$leadIp` to laptop 2's address. Start the ego endpoint first, then start the lead endpoint.

```powershell
# Laptop 1
.venv\Scripts\python.exe v2v_demo.py lan --role ego --vehicle-id VEHICLE_01 --peer-id VEHICLE_02 --bind $egoIp --port 50101 --peer-host $leadIp --peer-port 50102 --scenario slow --timeout 60

# Laptop 2
.venv\Scripts\python.exe v2v_demo.py lan --role lead --vehicle-id VEHICLE_02 --peer-id VEHICLE_01 --bind $leadIp --port 50102 --peer-host $egoIp --peer-port 50101 --scenario slow
```

Look for `Warning` on the ego terminal. Match the `message_id` in the `sent`, `received` and `approved_warning` records in `03_Detection_Reports/lan-lead.jsonl` and `03_Detection_Reports/lan-ego.jsonl`. The default lead sends three copies of the same packet to exercise duplicate suppression. Repeat with `--scenario crossing` and `--scenario pothole`. Swap `ego` and `lead` roles and keep each laptop's own ID, IP and port to verify the return direction. The receiver checks freshness against its own clock. Synchronize both clocks and use `--clocks-synced` on the receiver if recording one-way latency.

## Milestone verification

| Step | Files and verification |
| --- | --- |
| 11 · Shared-road UDP | `shared_road_env.py` and `shared_road_v2v.py` rendered on Windows with the SDL offscreen driver. Actual localhost sockets delivered 20 of 20 datagrams and local corroboration occurred at 5 s. |
| 12 · Guardian and notification | `safety_guardian.py`, `driver_notification.py` and `tests/test_shared_road.py` cover monitor, warning, corroboration, expiry and one notification per event. Run `unittest discover -s tests -v` as shown above. |
| 13 · Braking and stopped vehicle | `road_scenarios.py`, `shared_road_env.py` and `road_hazard_prediction.py` distinguish a scheduled brake event from ordinary closing and stopped obstacles. The replay detects the brake onset at 2 s over V2V. |
| 14 · Pedestrians | The pedestrian `video` command generates tracks. A crossing gets a high-priority warning, and the roadside control stays clear in all three evaluation modes. |
| 15 · Potholes | `Models/pothole_demo.onnx` and the `camera-eval` command matched six of seven held-out pothole boxes. The simulated pothole at 70 m produces a warning for the following vehicle. |
| 16 · Association and messages | `road_messages.py` and `udp_vehicle_simulation.py` support versioned packets and bounded association. Tests exercise malformed, stale, conflicting and missing evidence. The LAN replay exercises repeated datagrams. |
| 17 · Coordination and reasoning | `decision_coordinator.py` and `llm_proposal.py` route typed proposals to the Guardian. Stubbed Ollama responses verified validation and fallback. A live Ollama server was unavailable for this check. |
| 18 · Dashboard | The `viewer` command rendered the alert HUD. Windows offscreen checks exercised scenario switching and the local-only toggle. |
| 19 · Evaluation | `evaluate_road.py` and `evaluate_camera.py` write the CSVs above. The matched replays measured 1–3 s earlier approved warnings over localhost UDP, and total simulated packet loss preserved local warnings. |
| 20 · Two-laptop handoff | `lan_demo.py` has configurable endpoints and message-ID logs. Six two-process localhost runs passed, with one warning per run. The two-device Wi-Fi exchange is pending. |
