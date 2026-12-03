import { Canvas, useFrame } from "@react-three/fiber";
import { Environment, Html, Lightformer, OrbitControls } from "@react-three/drei";
import { MutableRefObject, ReactNode, useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { PARTS, PartDef, PartId } from "./parts";
import { SENSORS } from "../../utils/cmapss";

const CYAN = "#55D6E8", AMBER = "#E9A94B";
interface Goal { pos: THREE.Vector3; target: THREE.Vector3 }
const HOME: Goal = { pos: new THREE.Vector3(6.4, 2.8, 8.7), target: new THREE.Vector3(0, 0, 0) };

function Blades({ x, n, r0, r1, chord, pitch, speed, hl, color = CYAN, anim }: { x: number; n: number; r0: number; r1: number; chord: number; pitch: number; speed: number; hl: boolean; color?: string; anim: boolean }) {
  const g = useRef<THREE.Group>(null);
  const geo = useMemo(() => new THREE.BoxGeometry(chord, r1 - r0, 0.02), [chord, r0, r1]);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: hl ? AMBER : color, emissive: hl ? AMBER : color, emissiveIntensity: hl ? 0.9 : 0.35, metalness: 0.7, roughness: 0.35, transparent: true, opacity: 0.92 }), [hl, color]);
  useFrame((_, d) => { if (g.current && anim) g.current.rotation.x += speed * d; });
  return (<group ref={g} position={[x, 0, 0]}>{Array.from({ length: n }, (_, i) =>
    <group key={i} rotation={[(i / n) * Math.PI * 2, 0, 0]}><mesh geometry={geo} material={mat} position={[0, (r0 + r1) / 2, 0]} rotation={[0, pitch, 0]} raycast={() => null}/></group>)}</group>);
}
function Shell({ profile }: { profile: [number, number][] }) { // profile = [radius, x]; lathe Y maps to world +X
  const geo = useMemo(() => new THREE.LatheGeometry(profile.map(([r, x]) => new THREE.Vector2(r, x)), 56), [profile]);
  return (<group rotation={[0, 0, -Math.PI / 2]}>
    <mesh geometry={geo} raycast={() => null}><meshPhysicalMaterial color="#1b3a52" transparent opacity={0.14} side={THREE.DoubleSide} metalness={0.4} roughness={0.2} depthWrite={false}/></mesh>
    <mesh geometry={geo} raycast={() => null}><meshBasicMaterial color={CYAN} wireframe transparent opacity={0.2}/></mesh></group>);
}
const NACELLE: [number, number][] = [[1.3, 3.0], [1.4, 2.7], [1.45, 2.0], [1.4, 0.6], [1.2, -0.7], [0.95, -1.2]];
const CORE: [number, number][] = [[0.42, 2.3], [0.56, 1.6], [0.63, 0.2], [0.6, -0.8], [0.5, -1.8], [0.38, -2.8], [0.22, -3.3]];

function Part({ p, sel, hover, setHover, onSelect, children }: { p: PartDef; sel: PartId | null; hover: PartId | null; setHover: (i: PartId | null) => void; onSelect: (i: PartId | null) => void; children: (hl: boolean) => ReactNode }) {
  const hl = sel === p.id || hover === p.id;
  return (<group>{children(hl)}
    <mesh position={[p.cx, 0, 0]} rotation={[0, 0, Math.PI / 2]} onPointerOver={e => { e.stopPropagation(); setHover(p.id); document.body.style.cursor = "pointer"; }}
      onPointerOut={() => { setHover(null); document.body.style.cursor = ""; }} onClick={e => { e.stopPropagation(); onSelect(sel === p.id ? null : p.id); }}>
      <cylinderGeometry args={[p.r, p.r, p.len, 20]}/><meshBasicMaterial transparent opacity={0} depthWrite={false}/></mesh></group>);
}
function Marker({ p, sel, anim, onSelect, detail }: { p: PartDef; sel: PartId | null; anim: boolean; onSelect: (i: PartId | null) => void; detail?: boolean }) {
  const m = useRef<THREE.Mesh>(null), [h, setH] = useState(false), open = !!detail && (h || sel === p.id), chans = SENSORS.filter(s => p.channels.includes(s.key));
  useFrame(({ clock }) => { if (m.current && anim) m.current.scale.setScalar(1 + 0.4 * Math.sin(clock.elapsedTime * 2.4 + p.cx)); });
  const pick = (e: { stopPropagation: () => void }) => { e.stopPropagation(); onSelect(sel === p.id ? null : p.id); };
  return (<group position={[p.cx, p.my, 0]}>
    <mesh ref={m} onClick={pick}><sphereGeometry args={[0.07, 16, 16]}/><meshBasicMaterial color={sel === p.id ? AMBER : CYAN}/></mesh>
    {detail && <mesh onClick={pick} onPointerOver={e => { e.stopPropagation(); setH(true); document.body.style.cursor = "pointer"; }} onPointerOut={() => { setH(false); document.body.style.cursor = ""; }}><sphereGeometry args={[0.17, 12, 12]}/><meshBasicMaterial transparent opacity={0} depthWrite={false}/></mesh>}
    <Html center distanceFactor={detail ? undefined : 9} position={[0, open ? 0.5 : 0.26, 0]} zIndexRange={detail ? [10, 0] : undefined} style={{ pointerEvents: "none" }}>
      {open ? <div className="w-56 rounded border border-cyan/50 bg-midnight/90 p-2 text-left"><p className="font-mono text-[11px] text-cyan">{p.name}</p>
          {chans.length ? chans.map(c => <p key={c.key} className="text-[10px] leading-snug text-silver"><span className="text-ivory">{c.symbol}</span> {c.name}</p>) : <p className="text-[10px] text-silver">No documented C-MAPSS channel</p>}</div>
        : <span className="whitespace-nowrap rounded-sm border border-cyan/50 bg-midnight/80 px-1.5 py-0.5 font-mono text-[10px] text-cyan">{p.tag}</span>}</Html></group>);
}
function Beam({ anim }: { anim: boolean }) {
  const g = useRef<THREE.Group>(null), m = useRef<THREE.MeshBasicMaterial>(null);
  useFrame(({ clock }) => { if (!g.current || !m.current) return; const t = anim ? (clock.elapsedTime * 0.16) % 1 : 0.5; g.current.position.x = 3.4 - 6.8 * t; m.current.opacity = 0.05 + 0.14 * Math.sin(t * Math.PI); });
  return (<group ref={g} rotation={[0, Math.PI / 2, 0]}><mesh raycast={() => null}><circleGeometry args={[1.55, 64]}/><meshBasicMaterial ref={m} color={CYAN} transparent side={THREE.DoubleSide} blending={THREE.AdditiveBlending} depthWrite={false}/></mesh>
    <mesh raycast={() => null}><torusGeometry args={[1.55, 0.012, 8, 96]}/><meshBasicMaterial color={CYAN}/></mesh></group>);
}
function ScanRing({ x, r, arc, speed, color, anim }: { x: number; r: number; arc: number; speed: number; color: string; anim: boolean }) {
  const g = useRef<THREE.Group>(null);
  useFrame((_, d) => { if (g.current && anim) g.current.rotation.x += speed * d; });
  return <group ref={g} position={[x, 0, 0]}><mesh rotation={[0, Math.PI / 2, 0]} raycast={() => null}><torusGeometry args={[r, 0.014, 8, 128, arc]}/><meshBasicMaterial color={color} transparent opacity={0.8}/></mesh></group>;
}
function Airflow({ anim }: { anim: boolean }) { // illustrative airflow, not simulated physics
  const N = 520, ref = useRef<THREE.Points>(null);
  const [pos, col, vel] = useMemo(() => { const p = new Float32Array(N * 3), c = new Float32Array(N * 3), v = new Float32Array(N);
    for (let i = 0; i < N; i++) { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * 1.15; p.set([3.6 - Math.random() * 7.2, Math.cos(a) * r, Math.sin(a) * r], i * 3); v[i] = 0.8 + Math.random() * 0.9; } return [p, c, v]; }, []);
  useFrame((_, d) => { const pts = ref.current; if (!pts) return; const P = pts.geometry.attributes.position as THREE.BufferAttribute, C = pts.geometry.attributes.color as THREE.BufferAttribute;
    for (let i = 0; i < N; i++) { let x = P.getX(i); if (anim) { x -= vel[i] * d; if (x < -3.6) x = 3.6; P.setX(i, x); }
      const hot = x < -0.2; C.setXYZ(i, hot ? 0.91 : 0.33, hot ? 0.66 : 0.84, hot ? 0.29 : 0.91); } P.needsUpdate = true; C.needsUpdate = true; });
  return <points ref={ref} raycast={() => null}><bufferGeometry><bufferAttribute attach="attributes-position" array={pos} count={N} itemSize={3}/><bufferAttribute attach="attributes-color" array={col} count={N} itemSize={3}/></bufferGeometry>
    <pointsMaterial size={0.035} vertexColors transparent opacity={0.85} blending={THREE.AdditiveBlending} depthWrite={false}/></points>;
}
function Rig({ goal, ctl, instant }: { goal: MutableRefObject<Goal | null>; ctl: MutableRefObject<any>; instant: boolean }) {
  useFrame(({ camera }, d) => { const g = goal.current, c = ctl.current; if (!g || !c) return; const k = instant ? 1 : 1 - Math.exp(-4 * d);
    camera.position.lerp(g.pos, k); c.target.lerp(g.target, k); c.update();
    if (camera.position.distanceTo(g.pos) < 0.01 && c.target.distanceTo(g.target) < 0.01) goal.current = null; });
  return null;
}
function Glow({ anim }: { anim: boolean }) { const l = useRef<THREE.PointLight>(null); useFrame(({ clock }) => { if (l.current && anim) l.current.intensity = 6 + 2.5 * Math.sin(clock.elapsedTime * 1.3); }); return <pointLight ref={l} position={[-0.45, 0, 0]} color={AMBER} intensity={6} distance={4}/>; }

export default function EngineScene({ selected, onSelect, reduce, autoRotate, resetKey, detail }: { selected: PartId | null; onSelect: (i: PartId | null) => void; reduce: boolean; autoRotate: boolean; resetKey: number; detail?: boolean }) {
  const [hover, setHover] = useState<PartId | null>(null), anim = !reduce, ctl = useRef<any>(null), goal = useRef<Goal | null>(null);
  useEffect(() => { const p = PARTS.find(x => x.id === selected);
    const k = detail ? 1.3 : 1;
    goal.current = p ? { pos: new THREE.Vector3(p.cx + 4.2 * k, 1.9 * k, 6.4 * k), target: new THREE.Vector3(p.cx, 0, 0) } : HOME; }, [selected, resetKey, detail]);
  const P = (id: PartId) => PARTS.find(x => x.id === id)!, shared = { sel: selected, hover, setHover, onSelect };
  return (<Canvas camera={{ position: HOME.pos.toArray(), fov: 38 }} dpr={[1, 1.6]} gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }} onPointerMissed={() => onSelect(null)}>
    <fog attach="fog" args={["#101B29", 9, 22]}/><ambientLight intensity={0.35}/><pointLight position={[4, 3, 4]} color={CYAN} intensity={30}/><Glow anim={anim}/>
    <Environment resolution={128} frames={1}><Lightformer intensity={2} color={CYAN} position={[0, 4, 4]} scale={[8, 2, 1]}/><Lightformer intensity={1.5} color={AMBER} position={[-5, 0, 2]} scale={[2, 4, 1]}/><Lightformer intensity={1} color="#7aa7ff" position={[5, 1, -4]} scale={[6, 3, 1]}/></Environment>
    <gridHelper args={[16, 32, "#344B5D", "#182735"]} position={[0, -1.7, 0]}/>
    <Shell profile={NACELLE}/><Shell profile={CORE}/>
    <mesh rotation={[0, 0, -Math.PI / 2]} position={[0, 0, 0]} raycast={() => null}><cylinderGeometry args={[0.07, 0.07, 6.2, 12]}/><meshStandardMaterial color="#B9C5CD" metalness={0.9} roughness={0.3}/></mesh>
    <Part p={P("fan")} {...shared}>{hl => <><Blades x={2.5} n={28} r0={0.38} r1={1.25} chord={0.22} pitch={0.6} speed={1.4} hl={hl} anim={anim}/>
      <mesh position={[2.9, 0, 0]} rotation={[0, 0, -Math.PI / 2]} raycast={() => null}><coneGeometry args={[0.4, 0.85, 32]}/><meshStandardMaterial color={hl ? AMBER : "#B9C5CD"} metalness={0.9} roughness={0.2} emissive={hl ? AMBER : CYAN} emissiveIntensity={0.15}/></mesh></>}</Part>
    <Part p={P("compressor")} {...shared}>{hl => <>{[1.75, 1.4, 1.05, 0.7, 0.35].map((x, i) => <Blades key={x} x={x} n={30} r0={0.15} r1={0.5} chord={0.14} pitch={0.4} speed={(i % 2 ? -1 : 1) * 2.2} hl={hl} anim={anim}/>)}</>}</Part>
    <Part p={P("combustor")} {...shared}>{hl => <><mesh rotation={[0, 0, Math.PI / 2]} position={[-0.45, 0, 0]} raycast={() => null}><cylinderGeometry args={[0.52, 0.52, 0.7, 32, 1, true]}/><meshStandardMaterial color={AMBER} emissive={AMBER} emissiveIntensity={hl ? 1.6 : 0.7} transparent opacity={0.32} side={THREE.DoubleSide} depthWrite={false}/></mesh>
      {[-0.2, -0.45, -0.7].map(x => <mesh key={x} position={[x, 0, 0]} rotation={[0, Math.PI / 2, 0]} raycast={() => null}><torusGeometry args={[0.52, 0.012, 8, 48]}/><meshBasicMaterial color={AMBER}/></mesh>)}</>}</Part>
    <Part p={P("turbine")} {...shared}>{hl => <>{[-1.2, -1.55, -1.9].map((x, i) => <Blades key={x} x={x} n={26} r0={0.12} r1={0.45} chord={0.13} pitch={-0.45} speed={(i % 2 ? -1 : 1) * 2.8} hl={hl} color={AMBER} anim={anim}/>)}</>}</Part>
    <Part p={P("exhaust")} {...shared}>{hl => <mesh position={[-2.95, 0, 0]} rotation={[0, 0, Math.PI / 2]} raycast={() => null}><coneGeometry args={[0.25, 0.9, 24]}/><meshStandardMaterial color={hl ? AMBER : "#344B5D"} metalness={0.8} roughness={0.3} emissive={hl ? AMBER : CYAN} emissiveIntensity={0.2}/></mesh>}</Part>
    {PARTS.map(p => <Marker key={p.id} p={p} sel={selected} anim={anim} onSelect={onSelect} detail={detail}/>)}
    <Beam anim={anim}/><ScanRing x={0.6} r={1.75} arc={Math.PI * 1.3} speed={0.5} color={CYAN} anim={anim}/><ScanRing x={-0.6} r={1.95} arc={Math.PI * 0.9} speed={-0.35} color={AMBER} anim={anim}/><Airflow anim={anim}/>
    <Rig goal={goal} ctl={ctl} instant={reduce}/>
    <OrbitControls ref={ctl} makeDefault enableDamping dampingFactor={0.08} minDistance={3} maxDistance={20} enablePan={false} autoRotate={autoRotate} autoRotateSpeed={0.5} onStart={() => { goal.current = null; }}/>
  </Canvas>);
}
