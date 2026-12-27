#!/bin/bash
# Re-make the game's sprites. bake.sh <group...>: fire devil bust hand point pit l2
# Each group renders (Blender, Cycles on the GPU) or simulates into out/, then
# pack.py grades it and writes art/*.webp. Bump V in art.js afterwards.
# A quick look at one piece: bash go.sh devil.py mouth=0.5 name=test px=1.6
cd "$(dirname "$0")"; mkdir -p out; L=(); P=()
for g in "$@"; do case $g in
fire) L+=("sim.py kind=column res=232 frames=46 pre=44 name=columnF" "sim.py kind=breath res=196 frames=46 pre=0 name=breathF" "sim.py kind=jet res=224 frames=26 pre=26 name=jetF" "sim.py kind=blast res=100 frames=20 pre=0 name=blastF"); P+=(flame lick breath jet blast);;
devil) for i in 0 1 2 3 4 5 6; do m=$(python -c "print(round($i/6,4))"); L+=("devil.py mouth=$m name=F_devil$i res=0.0105 spp=160 px=2.5" "devil.py mouth=$m name=F_maw$i res=0.016 spp=128 px=1.25 pass=maw"); done; L+=("devil.py eye=1 name=F_eye res=0.0105 spp=160 px=2.5" "devil.py name=F_dcrack res=0.016 spp=64 px=1.25 pass=cracks"); P+=(devil);;
bust) L+=("bust.py name=F_bust res=0.018 spp=160 px=2" "bust.py name=F_bcrack res=0.03 spp=64 px=1 pass=cracks"); P+=(devil);;
hand) for i in $(seq 0 15); do c=$(python -c "print(round($i/15*0.76,4))"); L+=("hand.py curl=$c name=F_hand$i res=0.0105 spp=128 px=2.2" "hand.py curl=$c name=F_hfire$i res=0.016 spp=96 px=1.1 pass=fire"); done
  L+=("hand.py curl=0.3 full=1 name=F_arm res=0.012 spp=128 px=2.2" "hand.py curl=0.3 full=1 name=F_afire res=0.018 spp=96 px=1.1 pass=fire" "hand.py curl=0.76 name=F_hcrack res=0.014 spp=64 px=1.1 pass=cracks" "hand.py curl=0.3 full=1 name=F_acrack res=0.018 spp=64 px=1.1 pass=cracks"); P+=(hand);;
point) L+=("hand.py point=1 name=F_point px=2.5 res=0.014 spp=128"); P+=(l2);;
pit) L+=("pit.py layer=far name=F_pfar res=0.036 spp=256 px=2 exp=-2.5" "pit.py layer=near name=F_pnear res=0.022 spp=160 px=2"); for q in "A 1" "B 2"; do set -- $q; L+=("pit.py layer=far light=lava hot=$2 lava=4 name=F_pglow$1 res=0.05 spp=192 px=1 exp=-2.5"); done; P+=(pit);;
l2) L+=("dungeon.py name=F_dungeon res=0.03 spp=256 px=2 exp=-2.5" "gates.py part=frame" "gates.py part=leaf" "gates.py part=clouds px=1.5"); L+=("heart.py"); for p in back front helm pauldron; do L+=("armour.py part=$p name=F_a_$p px=2.5 spp=160"); done
  for p in upper fore fist lamp shutter ball trident xbow fork cage; do L+=("armour.py part=$p name=F_a_$p px=3.5 spp=160"); done; for p in kbody khelm kthigh kshin kboot; do L+=("armour.py part=$p name=F_a_$p px=4 spp=160"); done; P+=(l2);;
esac; done
printf '%s\n' "${L[@]}" | xargs -P 3 -I{} bash -c 'bash go.sh {}' && python pack.py $(printf '%s\n' "${P[@]}" | sort -u)
