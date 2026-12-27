# Qila Mubarak · True City 1670

The Blender scene uses the survey coordinate system in `City research/Working/city_data.py`. The research report documents the evidence and describes the earlier scene used for comparison. The final audit CSV measures the new build.

Open the packed True City file from the repository release in Blender 5.3. In Camera View, use the timeline markers to visit the principal buildings. The **Without suppositions** view layer hides separately tagged conjectural structures.

To rebuild locally, place the existing **Qila Mubarak - Covered Bazaar.blend** at this repository's root. It supplies the packed materials and reused objects. Run Blender 5.3 with `-b --factory-startup --python-exit-code 1 -P "True city/build.py" -- "Qila Mubarak - True City 1670.blend"`. The output is a separate scene. `True city/audit.py` runs the plan comparison and `True city/shoot.py` renders individual camera stills.
