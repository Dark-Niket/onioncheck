# Data guide (humans do this, not the agent)
- Take photos of onions spread on a plain surface, not touching. Include a coin in some.
- Vary light, background and phone. Start with about 150 photos; aim for several hundred onions per class.
- Label boxes in Roboflow or CVAT with: healthy, rotten, sprouted, damaged, coin. Export in YOLO format.
- Split 70/20/10 train/val/test. Photos of the same onions must stay in one split.
- Ask a trader or knowledgeable person to check labels.
- If you use public images, check the licence and record the source in docs/SOURCES.md.
