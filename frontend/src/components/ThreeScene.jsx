import { useRef, useMemo, Suspense } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Float, Environment } from '@react-three/drei'
import * as THREE from 'three'
import ErrorBoundary from './ErrorBoundary'

function CoreShape() {
  const meshRef = useRef()

  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = state.clock.elapsedTime * 0.08
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.12
    }
  })

  return (
    <Float speed={1.5} rotationIntensity={0.1} floatIntensity={0.5}>
      <mesh ref={meshRef} scale={1.8}>
        <torusKnotGeometry args={[1, 0.3, 128, 16]} />
        <meshPhysicalMaterial
          color="#4f46e5"
          emissive="#6366f1"
          emissiveIntensity={0.15}
          metalness={0.9}
          roughness={0.05}
          clearcoat={1}
          clearcoatRoughness={0.1}
          transparent
          opacity={0.85}
          envMapIntensity={2}
        />
      </mesh>
    </Float>
  )
}

function WireframeRing() {
  const ref = useRef()
  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.y = state.clock.elapsedTime * 0.15
      ref.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.1) * 0.1
    }
  })

  return (
    <mesh ref={ref} scale={2.6}>
      <torusKnotGeometry args={[1, 0.28, 64, 8]} />
      <meshBasicMaterial color="#6366f1" wireframe transparent opacity={0.08} />
    </mesh>
  )
}

function Particles({ count = 300 }) {
  const ref = useRef()
  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(2 * Math.random() - 1)
      const r = 3 + Math.random() * 4
      pos[i * 3] = r * Math.sin(phi) * Math.cos(theta)
      pos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
      pos[i * 3 + 2] = r * Math.cos(phi)
    }
    return pos
  }, [count])

  useFrame((state) => {
    if (ref.current) ref.current.rotation.y = state.clock.elapsedTime * 0.03
  })

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.04} color="#818cf8" transparent opacity={0.4} sizeAttenuation depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  )
}

function GlowRings() {
  const ref = useRef()
  useFrame((state) => {
    if (ref.current) ref.current.rotation.z = state.clock.elapsedTime * 0.05
  })

  return (
    <group ref={ref}>
      {[2.8, 3.2, 3.6].map((r, i) => (
        <mesh key={i} rotation={[Math.PI / 2 + i * 0.3, 0, 0]} scale={r}>
          <ringGeometry args={[0.98, 1.02, 64]} />
          <meshBasicMaterial color="#4f46e5" transparent opacity={0.06 - i * 0.015} side={THREE.DoubleSide} depthWrite={false} />
        </mesh>
      ))}
    </group>
  )
}

function SceneContent() {
  return (
    <>
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 5, 5]} intensity={0.4} />
      <pointLight position={[-3, 2, -3]} color="#818cf8" intensity={0.3} />
      <pointLight position={[3, -1, 3]} color="#4f46e5" intensity={0.2} />

      <GlowRings />
      <WireframeRing />
      <CoreShape />
      <Particles count={400} />

      <Suspense fallback={null}>
        <Environment preset="city" />
      </Suspense>

      <fog attach="fog" args={['#05050a', 6, 12]} />
    </>
  )
}

export default function ThreeScene() {
  return (
    <ErrorBoundary>
      <div className="absolute inset-0">
        <Canvas
          camera={{ position: [0, 0.5, 4.5], fov: 40 }}
          gl={{ antialias: true, alpha: true }}
          dpr={[1, 1.5]}
          onCreated={({ gl }) => gl.setClearColor(0x05050a, 0)}
        >
          <Suspense fallback={null}>
            <SceneContent />
          </Suspense>
        </Canvas>
      </div>
    </ErrorBoundary>
  )
}
