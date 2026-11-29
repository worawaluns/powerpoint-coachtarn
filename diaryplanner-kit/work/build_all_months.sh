#!/bin/bash
# Build every month's planner page and copy it into the site (Dec 2026 + all of 2027).
# Data: Jan 2027 = scratchpad root, Dec 2026 = dec/, other months = months/YYYY-MM/ (extras-pending-*.json, post-content-*.json, mj-*.md)
set -e
cd "$(dirname "$0")"
SITE=/home/user/diary-planner/public/plan
# January images and video posters live only in the site repo: link them in so the January page keeps them
[ -e post-images/final ] || ln -s $SITE/post-images/final post-images/final
[ -e posters ] || ln -s $SITE/posters posters
python3 build_liked.py 2027-01 >/dev/null && cp jan-calendar.html $SITE/index.html
for m in 2026-12 2027-02 2027-03 2027-04 2027-05 2027-06 2027-07 2027-08 2027-09 2027-10 2027-11 2027-12; do
  python3 build_liked.py $m >/dev/null && mkdir -p $SITE/$m && cp $m-calendar.html $SITE/$m/index.html
done
echo built all months
