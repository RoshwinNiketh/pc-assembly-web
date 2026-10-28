import raw from './fidelity-catalogue.json';
import type {Asset} from './catalogue';
export interface FidelityAsset extends Asset {
 fidelity:{classification:string;manufacturerCAD:boolean;referenceUrls:string[];unresolved:string[];reviewStatus:string};
}
// The lazy inspector imports metadata; GLBs load only after product selection.
export const fidelityCatalogue=raw as unknown as FidelityAsset[];
