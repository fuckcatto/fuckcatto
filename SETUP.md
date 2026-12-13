# Profile features

The root README is the profile. Theme-aware animated artwork, clickable navigation, a real GitHub guestbook, hidden linked rooms and real public commit history work without GitHub Pages.

Guestbook: issue #1. Visitors can leave public project feedback or react. The most-used reaction changes the mascot's effect after the next refresh. Comments are not copied to the profile. No visitor tracking.

Music: curated artist links work immediately. To opt in to weekly Last.fm top artists (not real-time activity), add repository Actions secrets LASTFM_USERNAME and LASTFM_API_KEY. Never publish a token in a commit. Without secrets, the profile stays in curated mode. Music links are not embedded playback.

Actions: Refresh profile runs every six hours, manually, and on guestbook comment creation/deletion. Reaction-only updates appear on the next scheduled run. GitHub may delay scheduled actions and cache images. Run manually for first verification.

The cat-octopus artwork is original and unofficial, inspired by the idea of GitHub's mascot; it is not the official logo or an affiliation claim.

No external widgets, no private repositories, no personal activity timestamps or unmoderated comment copying.
