# Qila Mubarak, Shahjahanabad, about 1670

A Blender model of the Red Fort in Delhi as it stood under Aurangzeb, before the losses of 1739 and 1857, with the town around it. Walls, gates,
courts, gardens and palaces stand at their surveyed places and levels. One Blender unit is one metre.

The model is too large for the repository itself. It is attached to the newest release:

| File in the release | |
|---|---|
| `Qila Mubarak - True City 1670.blend` | the fort and the town at their true plan. Open this one |
| `Qila Mubarak - Covered Bazaar.blend` | the earlier model. Only needed to build the file again; the build takes materials and finished buildings from it |

GitHub writes dots for the spaces in these names. Before you build, give the second file its own name back.

## Opening it

Blender 5.3 or newer. All pictures are packed in the file.

The timeline markers step through the cameras. The view layer **Without suppositions** leaves out everything that no source shows; it is switched
off for rendering until you tick *Use for Rendering*.

## How sure is it

Every object that shows in a render, but the lamps, the haze and the sown grass and flowers, has two properties, shown under Object Properties > Custom Properties:

- `part`: the code of the building in `City research/Parts table.csv`
- `certainty`: *measured* (a survey or a scaled drawing gives it), *recorded* (a text or an old plan of the time gives it), *likely* (follows from
  what is known), or *supposition* (nothing shows it; improvised in the style of the time)

The houses, workshops and yards between the known buildings of the fort are supposition as a whole: no plan older than the 1840s shows them. In the
town, the Jami Masjid, Chandni Chowk with its canal, the main squares and streets and five gates of the city are placed from maps and texts. The line
of the city wall between the gates is approximate, and the houses are supposition.
There are no human figures in the model.

`City research/Report.md` gives the evidence, compares the true plan with the earlier model and says what was built.

## Building it again

Put the Covered Bazaar file next to this README. From the folder `True city`, with Blender on the path:

```
blender -b --factory-startup --python-exit-code 1 -P build.py -- "../Qila Mubarak - True City 1670.blend"
blender -b "../Qila Mubarak - True City 1670.blend" --factory-startup --python-exit-code 1 -P audit.py -- "../City research/Final audit.csv"
blender -b "../Qila Mubarak - True City 1670.blend" --factory-startup --python-exit-code 1 -P audit_evaluated.py
blender -b "../Qila Mubarak - True City 1670.blend" --factory-startup --python-exit-code 1 -P overlaps.py
blender -b "../Qila Mubarak - True City 1670.blend" --factory-startup -P shoot.py -- "../Renders"
```

`build.py` starts from nothing on every run, so changes belong in the scripts: `tc_<name>.py` holds one part of the city, and the older scripts in
the top folder are the building kit they draw with. `audit.py` measures the finished file against the plan by casting rays at it and fails if
anything is out of tolerance. `audit_evaluated.py` looks for corners that a live bevel has thrown out of place and for gaps it has opened, and `overlaps.py` for faces that lie
in one plane, which Cycles would draw black. The build needs about 6 GB of free memory and 20 minutes.
