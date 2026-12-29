// "Stop all work" and "Continue all work": ae's own two calls. With nothing named, `pause` stops all work at once and
// `resume` ends only that, so what was paused by itself before stays paused.

import * as api from '../api.js';

export const stopAll = () => api.post('pause', { now: true });
export const continueAll = () => api.post('resume', {});
