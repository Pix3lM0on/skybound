# Local selectors use the dimension and position of each player.
execute at @a run team join sb_cr_warn @e[type=minecraft:creeper,distance=..10,team=]
execute at @a run effect give @e[type=minecraft:creeper,distance=..10] minecraft:glowing 1 0 true
# Wait for the glow to expire before releasing the team color.
execute as @e[type=minecraft:creeper,team=sb_cr_warn] at @s unless entity @a[distance=..10] unless data entity @s active_effects[{id:"minecraft:glowing"}] run team leave @s
