import type { Asset } from '../assets/catalogue';
export const motionInventory = (asset: Asset) => asset.movingParts;
// Inventory only: no Android motion code or assembly behavior is imported.
