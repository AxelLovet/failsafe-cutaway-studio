# Failsafe Publisher: privacy policy

Failsafe Publisher is a private tool with a single user: the owner of the YouTube channel Failsafe Cutaway (@failsafecutaway). It is not offered to anyone else.

- **What it accesses:** the owner's own channel, through YouTube API Services: uploading videos, setting their title, description, captions, thumbnail and visibility, reading their status, and reading the channel's YouTube Analytics figures.
- **Why:** to publish the channel's original films and to learn which subjects viewers find useful.
- **What it stores:** the authorization token, encrypted, as a GitHub Actions secret; the video numbers and publication dates, in this repository; aggregated figures per film, in a temporary cache refreshed daily. It collects no data about viewers.
- **Sharing:** none is sold or shared. Aggregated figures per film may be read by the AI service that writes the next scripts.
- **Removal:** the owner can revoke access at any time at https://myaccount.google.com/permissions ; the figures then expire from the cache within about a week.

This tool uses YouTube API Services. See the [YouTube Terms of Service](https://www.youtube.com/t/terms) and the [Google Privacy Policy](https://policies.google.com/privacy).
Contact: open an issue in this repository.
