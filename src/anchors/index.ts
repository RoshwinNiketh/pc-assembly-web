import type { Asset } from '../assets/catalogue';
export const declaredAnchors = (asset: Asset) => asset.anchors;
// Metadata positions are asset-local metres. Prefer the actual GLB node world matrix.
