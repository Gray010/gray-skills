---
name: will-this-sofa-fit
description: Answers whether a sofa, loveseat, sectional or sofa bed fits the person's room with a 3 ft walkway in front of it, from the Dreamy Home Style room planner's typical US sizes or the sofa's own size, and says which wall it goes against and by how many inches it fits or falls short. Use when someone asks will this sofa fit, will a sectional fit in my living room, or what size couch fits my room.
---

# Will this sofa fit?

This skill works only through the Dreamy Home Style connector that comes with this plugin. Its tools are
`will_it_fit`, `exterior_house_color`, `kitchen_sink_size`, `wall_oven_cutout`, `refrigerator_fit` and
`paint_color_match`. This skill uses `will_it_fit`. It needs no sign-in, and the connector keeps nothing the person
types.

## 1. Ask for the room and the sofa

You need:

- the room's width and length (`room_width`, `room_length`) and their units (`units`: ft, in, m or cm; feet unless
  the person says otherwise). Text such as 11'7" or 3.5 m can be passed as it is;
- the sofa: its kind (`piece`: "sofa", "loveseat", "sectional" or "sofa bed"), or, when the person has the sofa's
  listing or a tape measure, its own width along the wall and depth into the room (`piece_width`, `piece_depth`, in
  inches unless `piece_units` says cm).

Ask for what is missing in one short question. Never guess a room's size.

## 2. Ask the tool once

Call `will_it_fit` with what the person gave. Pass the sizes as they were given; do not convert them yourself.

## 3. Give its answer

Give the verdict and every number as the tool wrote them: yes or no, the wall the sofa goes against, and the inches to
spare or missing. Do not add up or round the numbers again.

- The sizes are typical US sizes unless the person gave the sofa's own. Say so, and say: Measure your room and the
  piece you mean to buy before you buy it.
- If it does not fit, offer one more call with a smaller kind (a loveseat instead of a sofa, a sofa instead of a
  sectional) or with the sofa's own size, and ask before making it.
- If the tool refuses (a size it cannot read, a piece it does not know), give its words as they are written and ask
  the person for what it needs.

End with the one link the last answer gives: it opens that room drawn to scale, with the sofa in place.

## What this skill does not do

It does not choose or recommend a sofa, and it sends nothing anywhere except the sizes to the connector's
`will_it_fit` tool.
