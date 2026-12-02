---
title: UAV-based behavior classification in tom turkey poults
summary: A small consumer UAV records the flock from above, and an object detection model classifies eight behaviors of individual poults, including mortality.
theme: behavior
status: published
order: 1
image: drone/labels.webp
image_alt: Drone view of young turkeys, each one boxed and coloured by its behavior
video: drone/behavior.mp4
video_caption: UAV footage with each bird detected and labelled by behavior.
result: Eight behaviors recognised with precision 0.90 and recall 0.87.
result_source: Calderone, Molins, Catania, Boney and Casella, Poultry Science, 2025. 160 tom turkeys, 5 to 32 days old.
---
Routine flock inspection in commercial poultry houses is labor-intensive. This study evaluated whether a small UAV could support part of that task.

A DJI Neo drone filmed 160 Nicholas Select tom turkeys from 5 to 32 days of age. Frames from the videos were labelled by hand and used to train a YOLO model that recognises eight behaviors: feeding, drinking, sitting, standing, perching, huddling, wing flapping, and dead.

On images the model had not seen, it reached precision 0.90, recall 0.87 and mAP50 0.89.

![A small drone resting on an open hand](drone/drone-hand.webp "The small drone used.")
![Drone flying inside the research room](drone/flight.mp4 "The drone flying inside the research room.")
![Young turkeys crowding around a camera on the floor](drone/poults.mp4 "Poults pecking at the camera.")

The 2,388 labelled images are published as an open dataset in *Scientific Data*, so other groups can train and compare their own models. A separate applied research note looked at how the poults responded to the drone itself.
