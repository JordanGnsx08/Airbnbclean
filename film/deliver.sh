#!/bin/bash
# OUT/master.mp4 -> JOS_1080p.mp4 (upload) + JOS_720p_light.mp4 (messaging)
set -e; cd "${1:-out}"; A="-c:a aac -b:a 192k -movflags +faststart -loglevel error -y"
ffmpeg -i master.mp4 -vf hqdn3d=1:1:1.5:1.5 -c:v libx264 -preset fast -profile:v high -b:v 8M -maxrate 13M -bufsize 16M -pix_fmt yuv420p $A JOS_1080p.mp4 &
ffmpeg -i master.mp4 -vf hqdn3d=2:2:3:3,scale=720:1280 -c:v libx264 -preset medium -b:v 1480k -maxrate 2600k -bufsize 4M -pix_fmt yuv420p ${A/192k/128k} JOS_720p_light.mp4 & wait
