# Physical parts

Look for drawings, existing models and measured hardware first. Use the possessions skill when the user owns the mating part. Ask only about unresolved decisions, in the usual rounds.

- What must fit, move or carry load? Establish units, reference faces, dimensions, tolerances and where each value came from.
- What needs a clear path during assembly and use? Check the fastener, its head and the tool separately. Include the direction of approach.
- How will the part be made and edited? For a printed part, consider orientation, supports, layer strength and fit allowance. Label estimates and missing measurements.

Before confirmation, summarize each requirement with its proposed check. Keep unknown limits explicit. Wait for confirmation before building.

## Handoff for generation

Pass the agreed dimensions and checks to the builder. Keep an editable model with named parameters. After adding features, intersect the resulting solid with each volume that must stay empty. Measure the minimum gap against the agreed allowance. Exercise a known bad variant to prove the check can fail.

For example, a plate has a 4.5 mm through hole at x = 20 mm. A driver needs a 10 mm diameter clear path above it. A 3 mm wide rib centered at x = 25 mm runs beside the hole. Its near face clears the bore by 1.25 mm but intrudes 1.5 mm into the driver's path. Test both. These dimensions are illustrative.

Use review-evidence on the exported part. Separate geometry checks from physical fit and load tests.
