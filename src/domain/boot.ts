export const BOOT_DURATION=11;
export function bootPresentation(elapsed:number){
 const t=Math.max(0,elapsed);
 return {arrival:Math.min(1,t/1.4),connection:Math.max(0,Math.min(1,(t-1.4)/1.6)),phase:t<1.4?'Setting up your desk':t<3?'Connecting display and USB peripherals':t<5.5?'POST · CPU / memory / graphics':t<8?'Booting PC Labz OS':'Welcome to your PC',screen:t<3?'off':t<5.5?'post':t<8?'boot':'desktop',complete:t>=BOOT_DURATION};
}
