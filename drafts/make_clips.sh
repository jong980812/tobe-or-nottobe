#!/bin/zsh
# Cuts the clips of the page out of real_data/ (the downloaded samples, not in the repository) into videos/.
# Every clip gets a .jpg poster, which is what shows before the clip plays and when motion is reduced.
# usage, from the repo root:  zsh drafts/make_clips.sh
set -e
R=real_data; V=videos; mkdir -p $V
X=(-an -c:v libx264 -pix_fmt yuv420p -profile:v main -movflags +faststart -v error -y)

# enc <in> <out> <filter> <crf> <poster: first|last|N>
enc(){ ffmpeg -i "$1" -vf "$3" -crf $4 $X $V/$2.mp4
  n=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $V/$2.mp4)
  case $5 in first) f=0;; last) f=$((n-1));; *) f=$5;; esac
  ffmpeg -v error -y -i $V/$2.mp4 -vf "select=eq(n\,$f)" -frames:v 1 -q:v 4 $V/$2.jpg }

# A sample is a context clip and two full clips (context, then a possible or an impossible future).
# The page shows the context and the two futures apart, so the context frames are cut off the full clips.
# sample <dir> <name> <out> <context frames> <fps to play at> <width> [crop]
sample(){ S="${7:+$7,}scale=$6:-2:flags=lanczos,setpts=N/$5/TB,fps=$5"
  enc $1/context/$2.mp4    ${3}_ctx "$S" 27 first
  enc $1/possible/$2.mp4   ${3}_pos "select=gte(n\,$4),$S" 27 last
  enc $1/impossible/$2.mp4 ${3}_imp "select=gte(n\,$4),$S" 27 last }

# The test, above the five steps: one ToBeSyn-R sample, cropped from a square to 16:9 and played at 20 frames a second instead of 30
sample $R/4_benchmarks/ToBeSyn-R flat_scooter task 48 20 512 "crop=512:288:0:96"
# The Reappear row of ToBeBench: one ToBeReal sample, shot at 60 frames a second and played at 12
sample $R/2_reappear_vs_empty/reappear hoot_ball tobereal_ball 27 12 640
# The Empty row: the same scene with no ball in the context
sample $R/2_reappear_vs_empty/empty hoot_ball tobereal_ball_empty 27 12 640
# One training pair of ToBeSyn-Pair (step 5)
sample $R/5_training_pair/reappear flat_ground_standing_object pair 32 16 256

# The four parts of ToBeBench: one full possible clip each
enc $R/4_benchmarks/ToBeSyn-P/possible/slope_down_cube.mp4       part_synp  "scale=384:-2:flags=lanczos" 27 20
enc $R/4_benchmarks/ToBeSyn-R/possible/slope_down_basketball.mp4 part_synr  "scale=384:-2:flags=lanczos" 27 20
enc $R/4_benchmarks/ToBeReal/possible/hoot_apple.mp4             part_real  "scale=640:-2:flags=lanczos,fps=30" 27 20
enc $R/4_benchmarks/ToBeRobot/possible/belt_opposite_soap.mp4    part_robot "scale=384:-2:flags=lanczos" 27 12

# Predictions decoded to pixels: 16 context frames, then 16 predicted frames, at 8 frames a second
D=$R/3_pixel_decoder
enc $D/ToBeSyn-P/real_video/flat_sphere.mp4 dec_synp_real "scale=384:-2:flags=lanczos" 25 28
enc $D/ToBeSyn-P/original/flat_sphere.mp4   dec_synp_orig "scale=384:-2:flags=lanczos" 25 28
enc $D/ToBeReal/real_video/hoot_ball.mp4    dec_real_real "scale=640:-2" 25 28
enc $D/ToBeReal/original/hoot_ball.mp4      dec_real_orig "scale=640:-2" 25 28
enc $D/ToBeReal/arp/hoot_ball.mp4           dec_real_arp  "scale=640:-2" 25 28
enc $D/ToBeReal/arp_lsm/hoot_ball.mp4       dec_real_lsm  "scale=640:-2" 25 28
ls -l $V | awk '{s+=$5} END {printf "%d files, %.1f MB\n", NR-1, s/1e6}'
