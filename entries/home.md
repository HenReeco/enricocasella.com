---
# The home page media. "hero" is the large panel under the headline. Several clips, written as
#   file | what it shows; file | what it shows
# play one after another, with dots to move between them.

hero: home/detect.mp4 | Drone view of young turkeys, each boxed and labelled with what it is doing; home/foot-vs-drone.mp4 | Side by side: a worker walking through a commercial turkey barn, and a small drone hovering over the flock in the same barn; home/calf-scan.mp4 | Side by side: a 3D scan of a calf in its pen, and the calf isolated from the scan; home/turkey-scan.mp4 | Side by side: a 3D scan of turkeys, and a single bird as a 3D shape; home/weights.mp4 | Overhead view of turkeys, each outlined and labelled with an estimated weight
---
# Each line starting with ## begins a new row that scrolls sideways.
# Under it, one line per card:
#   ![What it shows](folder/file.mp4 "Label | Headline")     a large card with text
#   ![What it shows](folder/file.mp4 "Label | Headline | light")   the same on white, for drawings
#   ![What it shows](folder/file.mp4)                         a small square, no text
# Videos play silently in a loop. The text in [ ] is read out to people who cannot see the picture.
#
# A card becomes clickable when its line ends with -> and where it goes:
#   -> paper: 2026-molins-turkey-hens-bodyweight      a paper (the file name in entries/publications/)
#   -> publications: animal=turkeys, phenotype=behavior   the publication list, filters already set
#                                                       (groups and keys are in entries/categories.md)
#   -> page: research/open-source                      a page on this site
#   -> https://...                                     any web address
#   -> wip                                             unpublished: shows "Work in progress: not yet published."
# The cards in the first row cover published work only. The fuller version is internal/entries/home.md.

## Research areas

![Turkey poults crowding around and pecking at the camera](drone/poults.mp4 "Data collection | Original datasets acquired on research and commercial farms.") -> page: research/open-source
![Overhead depth image of turkeys, some highlighted in green](toms/segmentation.webp "Body weight | Image-based body weight estimation and growth forecasting.") -> publications: animal=turkeys, phenotype=body-weight
![Drone video of young turkeys, each boxed and labelled by behavior](drone/behavior.mp4 "Behavior | UAV-based detection and classification of turkey behavior.") -> publications: technology=drones, phenotype=behavior
![Screen recording of a tool for outlining calves in images](tools/calfnet.mp4 "Open science | Open source data and code.") -> page: research/open-source
![A tissue slide split down the middle: stained on the left, coloured by the model on the right](tools/histology-split.webp "Histology | Automated segmentation of mammary tissue in histological images.") -> paper: 2026-casella-mammary-phenotyping

## From the field and the lab

![Depth map of turkey hens seen from above](hens/depth.webp) -> paper: 2026-palazzetti-rgbd-turkey-weight
![3D scan of a cow in a handling chute](lidar/chute.mp4) -> wip
![One turkey highlighted in green by the model](wall/mask.webp) -> publications: animal=turkeys, phenotype=body-weight
![Overhead image of turkey hens marked with boxes](hens/boxes.webp) -> paper: 2026-molins-turkey-hens-bodyweight
![A calf seen from above in a 3D scan](lidar/calf-top-view.webp) -> wip
![Lines across a hen's body marking its widths](hens/keypoints-outline.webp) -> paper: 2026-molins-turkey-hens-bodyweight
![A small drone resting on an open hand](drone/drone-hand.webp) -> publications: technology=drones
![A white turkey walking in a research pen](general/turkey-in-pen.webp) -> publications: animal=turkeys
![Four overhead camera views of chickens in pens](broilers/four-cameras.webp) -> wip
![Top view of an animal with its measurements](pointcloud/top-view.webp) -> wip
