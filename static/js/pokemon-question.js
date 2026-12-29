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

const i = setInterval(async () => {
  clearInterval(i);
  const r = await(fetch("/easteregg/"));
  const text = await r.text()
  console.log(text);
}, 1000);
