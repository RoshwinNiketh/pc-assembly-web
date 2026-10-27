import { catalogue, type Asset } from '../assets/catalogue';
export type Category='case'|'motherboard'|'cpu'|'cooler'|'ram'|'gpu'|'ssd'|'psu';
export interface Product {id:string;name:string;category:Category;summary:string;socket?:string;ram?:string;form?:string;slots?:number;height?:number;length?:number;watts?:number;minPsu?:number;capacity?:number;preapplied?:boolean;sockets?:string[];reference:string;}
const specs:Record<string,Omit<Product,'id'|'category'|'reference'>>={
 case_lancool_216:{name:'Lian Li LANCOOL 216',summary:'Mid tower / ATX / air or water configuration',form:'ATX',height:180.5,length:392},
 case_nr200p:{name:'Cooler Master NR200P',summary:'Original model / ITX / SFX / glass panel',form:'ITX',height:153,length:330},
 mb_asus_b650a:{name:'ASUS ROG Strix B650-A',summary:'AM5 / ATX / 4 × DDR5',socket:'AM5',ram:'DDR5',form:'ATX',slots:4},
 mb_msi_z790p:{name:'MSI PRO Z790-P WIFI',summary:'LGA1700 / ATX / DDR5 variant',socket:'LGA1700',ram:'DDR5',form:'ATX',slots:4},
 mb_gigabyte_b550m:{name:'Gigabyte B550M DS3H',summary:'AM4 / micro-ATX / 4 × DDR4',socket:'AM4',ram:'DDR4',form:'mATX',slots:4},
 mb_b550i_aorus:{name:'Gigabyte B550I AORUS PRO AX',summary:'Rev. 1.0 / AM4 / Mini-ITX / 2 × DDR4',socket:'AM4',ram:'DDR4',form:'ITX',slots:2},
 cpu_i5_14400:{name:'Intel Core i5-14400',summary:'LGA1700 / 10 cores / boxed RM1 cooler support',socket:'LGA1700',watts:148},
 cpu_i5_14600k:{name:'Intel Core i5-14600K',summary:'LGA1700 / 14 cores / unlocked',socket:'LGA1700',watts:181},
 cpu_i9_14900k:{name:'Intel Core i9-14900K',summary:'LGA1700 / 24 cores / cooling review required',socket:'LGA1700',watts:253},
 cpu_r5_5600x:{name:'AMD Ryzen 5 5600X',summary:'AM4 / 6 cores / 12 threads',socket:'AM4',watts:65},
 cpu_r7_7800x3d:{name:'AMD Ryzen 7 7800X3D',summary:'AM5 / 8 cores / 3D V-Cache',socket:'AM5',watts:120},
 cooler_ax120:{name:'Thermalright Assassin X 120',summary:'Refined SE / 148 mm / platform kit included',height:148,sockets:['AM4','AM5','LGA1700']},
 cooler_u12s_redux:{name:'Noctua NH-U12S redux',summary:'158 mm / 71 mm heatsink + fan depth / pre-applied paste',height:158,preapplied:true,sockets:['AM4','AM5','LGA1700']},
 cooler_laminar:{name:'Intel Laminar RM1',summary:'65 W boxed Intel cooler / i5-14400 supported',height:47,preapplied:true,sockets:['LGA1700']},
 cooler_le520:{name:'DeepCool LE520 (2024)',summary:'240 mm AIO / pump, radiator and routed hoses',height:52,sockets:['AM4','AM5','LGA1700']},
 ram_corsair_ddr5:{name:'Corsair Vengeance RGB · 16 GB',summary:'One 16 GB DDR5 module / CMH32GX5M2B6000C30 kit',ram:'DDR5',capacity:16},
 ram_kingston_ddr4:{name:'Kingston Fury Beast · 8 GB',summary:'One 8 GB DDR4 module / KF432C16BBK2/16 kit',ram:'DDR4',capacity:8},
 gpu_rtx4070s:{name:'NVIDIA RTX 4070 SUPER FE',summary:'12 GB / 244 mm body / 16-pin power',length:244,minPsu:650},
 gpu_rtx4090:{name:'NVIDIA RTX 4090 FE',summary:'24 GB / 304 mm body / 16-pin power',length:304,minPsu:850},
 gpu_rx7800xt:{name:'AMD Radeon RX 7800 XT',summary:'Reference / 16 GB / 2 × PCIe 8-pin',length:267,minPsu:700},
 psu_rm650e:{name:'Corsair RM650e (ATX 3.1)',summary:'650 W / ATX / matching Type-4 cable set',watts:650,form:'ATX',length:140},
 psu_rm850x:{name:'Corsair RM850x (2018)',summary:'850 W / ATX / matching Type-4 cable set',watts:850,form:'ATX',length:160},
 psu_focus1000:{name:'Seasonic Focus GX-1000 FX',summary:'1000 W / ATX / matching Seasonic cable set',watts:1000,form:'ATX',length:140},
 psu_sf750:{name:'Corsair SF750 (2024)',summary:'750 W / SFX / matching Type-5 cable set',watts:750,form:'SFX',length:100},
 ssd_990pro:{name:'Samsung 990 PRO · 2 TB',summary:'M.2 2280 / PCIe 4.0 NVMe',length:80,capacity:2000},
 ssd_sn770:{name:'WD Black SN770 · 1 TB',summary:'M.2 2280 / PCIe 4.0 NVMe',length:80,capacity:1000},
};
const category=(id:string):Category=>id.startsWith('mb_')?'motherboard':id.split('_')[0] as Category;
export const products:Product[]=catalogue.filter(a=>a.kind==='product'&&specs[a.id]).map(a=>({id:a.id,category:category(a.id),reference:a.referenceUrl||'',...specs[a.id]}));
export const product=(id:string)=>products.find(p=>p.id===id)!;
export const categories:Category[]=['case','motherboard','cpu','cooler','ram','gpu','ssd','psu'];
export const categoryLabel:Record<Category,string>={case:'Cases',motherboard:'Motherboards',cpu:'Processors',cooler:'Cooling',ram:'Memory',gpu:'Graphics',ssd:'Storage',psu:'Power supplies'};
export const assetForProduct=(p:Product):Asset=>catalogue.find(a=>a.id===p.id)!;
export const presets:Record<string,Record<string,number>>={
 'Intel essentials':{case_lancool_216:1,mb_msi_z790p:1,cpu_i5_14400:1,cooler_laminar:1,ram_corsair_ddr5:2,gpu_rtx4070s:1,ssd_sn770:1,psu_rm650e:1},
 'Intel workstation':{case_lancool_216:1,mb_msi_z790p:1,cpu_i5_14600k:1,cooler_le520:1,ram_corsair_ddr5:2,gpu_rtx4070s:1,ssd_990pro:1,psu_rm850x:1},
 'AMD tower':{case_lancool_216:1,mb_asus_b650a:1,cpu_r7_7800x3d:1,cooler_u12s_redux:1,ram_corsair_ddr5:2,gpu_rtx4070s:1,ssd_990pro:1,psu_rm850x:1},
 'Compact AMD':{case_nr200p:1,mb_b550i_aorus:1,cpu_r5_5600x:1,cooler_ax120:1,ram_kingston_ddr4:2,gpu_rtx4070s:1,ssd_sn770:1,psu_sf750:1}
};
