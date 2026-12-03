import type { SensorDef } from "../types";
// C-MAPSS channel definitions (subset). Dataset channels are NOT mapped to physical engine positions here.
export const SENSORS: SensorDef[] = [
 {key:"s_2",symbol:"T24",name:"Total temperature at LPC outlet",unit:"°R",group:"Temperature"},
 {key:"s_3",symbol:"T30",name:"Total temperature at HPC outlet",unit:"°R",group:"Temperature"},
 {key:"s_4",symbol:"T50",name:"Total temperature at LPT outlet",unit:"°R",group:"Temperature"},
 {key:"s_7",symbol:"P30",name:"Total pressure at HPC outlet",unit:"psia",group:"Pressure"},
 {key:"s_11",symbol:"Ps30",name:"Static pressure at HPC outlet",unit:"psia",group:"Pressure"},
 {key:"s_8",symbol:"Nf",name:"Physical fan speed",unit:"rpm",group:"Speed"},
 {key:"s_9",symbol:"Nc",name:"Physical core speed",unit:"rpm",group:"Speed"},
 {key:"s_12",symbol:"phi",name:"Ratio of fuel flow to Ps30",unit:"pps/psi",group:"Other"},
 {key:"s_15",symbol:"BPR",name:"Bypass ratio",unit:"–",group:"Other"},
 {key:"s_21",symbol:"W32",name:"LPT coolant bleed",unit:"lbm/s",group:"Other"},
];
export const sensorDef = (k: string) => SENSORS.find(s => s.key === k)!;
