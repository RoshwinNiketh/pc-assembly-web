export const cameraCommand=(command:'focus'|'table'|'reset')=>window.dispatchEvent(new CustomEvent('pc-labz-camera',{detail:command}));
