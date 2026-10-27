import {product} from './products';
export function portNames(id:string):string[]{
 if(id.startsWith('gpu_'))return ['HDMI','DisplayPort','PCIe x16 edge connector',id.includes('rx')?'2 × PCIe 8-pin power':'16-pin GPU power'];
 if(id.startsWith('mb_'))return ['CPU socket',`${product(id)?.ram||'Memory'} DIMM slots`,'PCIe x16','M.2 NVMe','24-pin ATX power','EPS CPU power','CPU fan header','Front-panel power header','USB',...(id==='mb_gigabyte_b550m'?['HDMI','DVI-D','PS/2']:['HDMI','DisplayPort']), 'Ethernet RJ-45','Audio'];
 if(id.startsWith('psu_'))return ['IEC AC input','Power switch','Matching modular PSU outputs (use this PSU’s own cable set)'];
 return [];
}
