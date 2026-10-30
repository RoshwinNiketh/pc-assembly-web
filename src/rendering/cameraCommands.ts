export const cameraCommand=(command:'focus'|'table'|'reset'|'display')=>window.dispatchEvent(new CustomEvent('pc-labz-camera',{detail:command}));
