---
name: kitchen-fit-and-paint-color
description: Answers which kitchen sink a sink base cabinet takes, which wall ovens or microwave drawers go into a cabinet cutout and which refrigerators fit an opening, each by the makers' own installation sheets, and finds the closest Sherwin-Williams, Benjamin Moore and Behr paint colors to a color or shows a paint color on a sample house, with the maths of Dreamy Home Style's tool pages. Use when someone asks what size sink fits a 36 inch cabinet, will this wall oven fit my cutout, what fridge fits my opening, which paint color matches this one, or how a color would look on a house.
---

# Kitchen fit and paint color

This skill works only through the Dreamy Home Style connector that comes with this plugin. Its tools are
`will_it_fit`, `exterior_house_color`, `kitchen_sink_size`, `wall_oven_cutout`, `refrigerator_fit` and
`paint_color_match`. This skill uses the last five: each runs the maths of one of Dreamy Home Style's tool pages. They
need no sign-in, and the connector keeps nothing the person types.

## 1. Pick the tool and ask for what it needs

- **A kitchen sink:** `kitchen_sink_size` with the sink base cabinet's width (`cabinet_width`: the size printed on
  it, SB36 is 36), or the sink's width when the person has the sink and asks which cabinet it needs (`sink_width`),
  and the mount (`mount`: undermount, drop-in or farmhouse).
- **A wall oven or microwave drawer:** `wall_oven_cutout` with the appliance (`appliance`, such as 30-single or
  24-drawer) and the cabinet cutout's width and height (`cutout_width`, `cutout_height`), and its depth when the
  person has it (`cutout_depth`).
- **A refrigerator:** `refrigerator_fit` with the opening's width (`opening_width`), its height to the cabinet above
  and its depth when the person has them (`opening_height`, `opening_depth`), whose clearances to use (`maker`),
  whether a wall stands beside the door's hinge (`wall_beside_hinge`), and the person's own fridge when they have one
  in mind (`fridge_width`, `fridge_height`, `fridge_depth`).
- **A paint color to match:** `paint_color_match` with the color as a code (`color`, such as #9caf88).
- **A color on a house:** `exterior_house_color` with the color as a code (`color`) and one of the sample houses
  (`house`: board-and-batten, cedar-shingle or brick).

Sizes are inches unless the person says cm (`units`); text such as 28 1/2 or 28½ can be passed as it is. Ask for what
is missing in one short question. Never guess a size. A color needs its code: when the person names a color without
one, ask for the code on the paint maker's chip or from a photo.

## 2. Ask the tool once

Call the tool with what the person gave. Pass the sizes as they were given; do not convert them yourself.

## 3. Give its answer

Give every number, model and color as the tool wrote them. Do not add up, round or re-order them.

- The kitchen answers go by each maker's own sheet for the models read, and a model's own sheet wins over any rule.
  Say: Measure your room and the piece you mean to buy before you buy it.
- The paint answers come from each brand's own digital colors, and a screen is not paint. Say: Check a real chip or a
  sample on your wall before you buy.
- If the tool refuses (a size it cannot read, a color with no code), give its words as they are written and ask the
  person for what it needs.

End with the one link the answer gives: it opens that tool's page on the same numbers.

## What this skill does not do

It does not choose or recommend a sink, an appliance or a paint, and it sends nothing anywhere except what the person
gave to the connector's `kitchen_sink_size`, `wall_oven_cutout`, `refrigerator_fit`, `paint_color_match` and
`exterior_house_color` tools.
