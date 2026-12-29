/*
 * @licstart  The following is the entire license notice for the 
 * JavaScript code in this page.
 * 
 *  Copyright (C) 2026 twonum.org, otherwise known as Cadence A.
 *  <https://www.twonum.org/>
 * 
 *  This file is part of the twonum.org software.
 * 
 *  twonum.org is free software: you can redistribute it and/or modify
 *  it under the terms of the GNU Affero General Public License as
 *  published by the Free Software Foundation, either version 3 of the
 *  License, or (at your option) any later version.
 * 
 *  twonum.org is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU Affero General Public License for more details.
 * 
 *  You should have received a copy of the GNU Affero General Public
 *  License along with twonum.org.  If not, see
 *  <https://www.gnu.org/licenses/>.
 * 
 * SPDX-License-Identifier: AGPL-3.0-or-later
 * 
 * @licend  The above is the entire license notice
 * for the JavaScript code in this page.
 */

'use strict';

const DEFAULT_LINK = 'https://listenbrainz.org/user/twonum/';

const nowPlayingElem = document.getElementById('now-playing');
const cover = document.getElementById('now-playing-cover');
const coverLink = document.getElementById('now-playing-cover-link');
const track = document.getElementById('now-playing-track');
const artist = document.getElementById('now-playing-artist');
const release = document.getElementById('now-playing-release');
const updateTimeElem = document.getElementById('now-playing-update-time')

const nowPlayingCoverPlaceholder = cover.src;

let updateCount = 0;
let mainUpdateInterval;
let updatingNow = true;

coverLink.addEventListener('click', (event) => {
  event.preventDefault();

  if (nowPlayingElem.className === 'playing') {
    window.open(
        coverLink.href,
        'twonum.org now playing cover art',
        'popup=yes,width=700,height=700',
    );
  }
});

function countNowPlayingSeconds() {
  if (updatingNow) {
    updateTimeElem.innerText = 'updating now...';
    return 0;
  }

  const secondsAgo = Math.floor((Date.now() - window.nowPlayingQueryTime.getTime()) / 1000);

  if (typeof secondsAgo === 'undefined') {
    updateTimeElem.innerText = 'updated...well, sometime';
  } else if (secondsAgo === 0) {
    updateTimeElem.innerText = 'updated now';
  } else if (secondsAgo === 1) {
    updateTimeElem.innerText = 'updated 1 second ago';
  } else {
    updateTimeElem.innerText = `updated ${secondsAgo} seconds ago`;
  }

  return secondsAgo;
}

function updateNowPlaying(first=false) {
  (async () => {
    if (updateCount >= 15) {  // 15 * 2 = 30 minutes
      clearInterval(mainUpdateInterval);
    } else {
      ++updateCount;
      updatingNow = true;
      countNowPlayingSeconds();  // manually change status to updating now
    }

    const nowPlayingResp = await fetch('/api/v1/whats-cadence-vibing-to/', {
      headers: {
        Accept: 'application/json'
      }
    });
    const nowPlaying = await nowPlayingResp.json();

    window.nowPlayingQueryTime = new Date(nowPlaying.query_time);

    if (nowPlaying.track_title) {
      nowPlayingElem.className = 'playing';

      track.innerText = nowPlaying.track_title;
      artist.innerText = nowPlaying.artist_name;
      release.innerText = nowPlaying.release_title;
    } else {
      nowPlayingElem.className = '';

      track.innerText = 'not playing';
      artist.innerText = '―';
      release.innerText = '―';
    }

    if (nowPlaying.cover_url) {
      coverLink.setAttribute('aria-disabled', 'false');
      cover.src = nowPlaying.cover_url;
      // noinspection JSUnresolvedReference
      coverLink.href = nowPlaying.cover_full_size_url;
    } else {
      coverLink.setAttribute('aria-disabled', 'true');
      cover.src = nowPlayingCoverPlaceholder;
      coverLink.href = nowPlayingCoverPlaceholder;
    }

    if (nowPlaying.listenbrainz_url) {
      track.href = nowPlaying.listenbrainz_url;
    } else {
      track.href = DEFAULT_LINK;
    }

    updatingNow = false;

    const seconds = countNowPlayingSeconds();

    if (first) {
      const interval = setInterval(() => {
        clearInterval(interval);
        mainUpdateInterval = setInterval(updateNowPlaying, 30000);
        updateNowPlaying();
      }, (30 - seconds) * 1000)
    }
  })();
}

updateNowPlaying(true);

setInterval(countNowPlayingSeconds, 1000);
