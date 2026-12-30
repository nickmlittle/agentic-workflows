// "Pause all work", "Stop all work" and "Continue all work": ae's own calls. With nothing named, `pause` holds all work
// in every project: nothing new begins, and what's running finishes its step, or with `now` is stopped at once. `resume`
// ends only that, so what was paused by itself before stays paused.

import * as api from '../api.js';

export const pauseAll = () => api.post('pause', {});

export const stopAll = () => api.post('pause', { now: true });
export const continueAll = () => api.post('resume', {});
