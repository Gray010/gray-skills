---
name: will-my-bed-and-nightstands-fit
description: Answers whether a bed (twin, full, queen, king or California king) fits the person's bedroom with a nightstand on each side and a 3 ft walkway at its foot, from the Dreamy Home Style room planner's typical US sizes or the person's own, and says which wall takes the bed and how many inches are left or missing. Use when someone asks will a king bed fit in my room, is there room for nightstands, or will my bed and nightstands fit.
---

# Will my bed and nightstands fit?

This skill works only through the Dreamy Home Style connector that comes with this plugin. Its tools are
`will_it_fit`, `exterior_house_color`, `kitchen_sink_size`, `wall_oven_cutout`, `refrigerator_fit` and
`paint_color_match`. This skill uses `will_it_fit`. It needs no sign-in, and the connector keeps nothing the person
types.

## 1. Ask for the room, the bed and the nightstands

You need:

- the room's width and length (`room_width`, `room_length`) and their units (`units`: ft, in, m or cm; feet unless
  the person says otherwise);
- the bed's size: "twin", "full", "queen", "king" or "California king". A bed with no size is read as a queen: say so;
- how many nightstands (two unless the person says otherwise), and their width if the person knows it.

Ask for what is missing in one short question. Never guess a room's size.

## 2. The bed alone

Call `will_it_fit` with the room and `piece` set to the bed's size. Its answer gives the bed's typical width and length,
the wall its head goes against, and whether it fits with a 3 ft walkway at its foot.

## 3. The nightstands' width

If the person gave the nightstands' width, use it. If not, call `will_it_fit` once with the same room and `piece` set
to "nightstand": its answer gives a typical nightstand's width and the range most are made in.

## 4. The bed with its nightstands, as one run along the wall

Call `will_it_fit` once more with the same room and units, without `piece`, and with:

- `piece_width`: the bed's width plus each nightstand's width (a queen bed at 64 in with two nightstands at 23 in is
  110 in);
- `piece_depth`: the bed's length;
- `piece_units`: the unit the answers wrote (in, or cm when the room was given in m or cm).

Use the numbers the answers wrote; add only these widths.

## 5. Tell the person

- The bed alone: the first line of step 2's answer, as it is written.
- The bed with its nightstands: step 4's verdict and numbers, as they are written, saying that the piece it measured is
  the bed with its nightstands beside it.
- If the bed fits but the nightstands do not, say how many inches are missing (step 4's answer) and offer the ways
  out: narrower nightstands (step 3's range), one nightstand, or the next smaller bed size. Ask before another call.
- The sizes are typical US sizes unless the person gave their own. Say so, and say: Measure your room and the
  piece you mean to buy before you buy it.
- If the tool refuses, give its words as they are written and ask the person for what it needs.

End with the one link step 2's answer gives: it opens that room drawn to scale, with the bed in place.

## What this skill does not do

It does not choose or recommend a bed or nightstands, and it sends nothing anywhere except the sizes to the
connector's `will_it_fit` tool.
