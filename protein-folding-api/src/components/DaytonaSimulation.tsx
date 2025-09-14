import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
// import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';

interface SimulationData {
  trajectory: Array<{
    frame: number;
    time: number;
    coordinates: Array<{x: number, y: number, z: number}>;
  }>;
  plots: {
    rmsd: Array<{x: number, y: number}>;
    energy: Array<{x: number, y: number}>;
    gyration: Array<{x: number, y: number}>;
    secondary: Array<{
      x: number;
      helix: number;
      sheet: number;
      coil: number;
    }>;
  };
  summary: {
    stabilityScore: number;
    bindingSites: Array<{
      residues: number[];
      affinity: number;
      ligandType: string;
    }>;
    foldingEvents: Array<{
      timestamp: number;
      eventType: string;
      description: string;
      confidence: number;
    }>;
  };
}

interface DaytonaSimulationProps {
  simulationData?: SimulationData;
  workflowId?: string;
}

export function DaytonaSimulation({ simulationData }: DaytonaSimulationProps) {
  const mountRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<THREE.Scene | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const [currentFrame, setCurrentFrame] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [selectedPlot, setSelectedPlot] = useState<'rmsd' | 'energy' | 'gyration' | 'secondary'>('rmsd');

  useEffect(() => {
    if (!mountRef.current || !simulationData) return;

    // Initialize Three.js scene
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0a0a);
    scene.fog = new THREE.Fog(0x0a0a0a, 50, 200);

    // Camera setup
    const camera = new THREE.PerspectiveCamera(
      75,
      mountRef.current.clientWidth / mountRef.current.clientHeight,
      0.1,
      1000
    );
    camera.position.set(50, 50, 50);

    // Renderer setup
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(mountRef.current.clientWidth, mountRef.current.clientHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    mountRef.current.appendChild(renderer.domElement);

    // Controls
    // const controls = new OrbitControls(camera, renderer.domElement);
    // controls.enableDamping = true;
    // controls.dampingFactor = 0.05;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0x404040, 0.5);
    scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
    directionalLight.position.set(50, 50, 50);
    directionalLight.castShadow = true;
    scene.add(directionalLight);

    // Add coordinate axes helper
    const axesHelper = new THREE.AxesHelper(20);
    scene.add(axesHelper);

    // Create protein structure
    const proteinGroup = new THREE.Group();
    updateProteinStructure(proteinGroup, simulationData.trajectory[currentFrame]);
    scene.add(proteinGroup);

    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    // Handle window resize
    const handleResize = () => {
      if (!mountRef.current) return;
      camera.aspect = mountRef.current.clientWidth / mountRef.current.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(mountRef.current.clientWidth, mountRef.current.clientHeight);
    };
    window.addEventListener('resize', handleResize);

    sceneRef.current = scene;
    rendererRef.current = renderer;

    return () => {
      window.removeEventListener('resize', handleResize);
      if (mountRef.current && renderer.domElement) {
        mountRef.current.removeChild(renderer.domElement);
      }
      renderer.dispose();
    };
  }, [simulationData]);

  // Update protein structure for current frame
  const updateProteinStructure = (group: THREE.Group, frame: any) => {
    // Clear existing objects
    while (group.children.length > 0) {
      group.remove(group.children[0]);
    }

    if (!frame || !frame.coordinates) return;

    // Create atoms as spheres
    const atomGeometry = new THREE.SphereGeometry(0.5, 16, 16);

    frame.coordinates.forEach((coord: any, index: number) => {
      const material = new THREE.MeshPhongMaterial({
        color: getAtomColor(index),
        emissive: getAtomColor(index),
        emissiveIntensity: 0.2,
      });

      const atom = new THREE.Mesh(atomGeometry, material);
      atom.position.set(coord.x, coord.y, coord.z);
      atom.castShadow = true;
      atom.receiveShadow = true;
      group.add(atom);

      // Add bonds between consecutive atoms
      if (index > 0) {
        const prevCoord = frame.coordinates[index - 1];
        const bondGeometry = new THREE.CylinderGeometry(0.1, 0.1, 1);
        const bondMaterial = new THREE.MeshPhongMaterial({ color: 0x666666 });
        const bond = new THREE.Mesh(bondGeometry, bondMaterial);

        const start = new THREE.Vector3(prevCoord.x, prevCoord.y, prevCoord.z);
        const end = new THREE.Vector3(coord.x, coord.y, coord.z);
        const center = new THREE.Vector3().addVectors(start, end).multiplyScalar(0.5);

        bond.position.copy(center);
        bond.lookAt(end);
        bond.rotateX(Math.PI / 2);
        bond.scale.y = start.distanceTo(end);

        group.add(bond);
      }
    });

    // Center the structure
    const box = new THREE.Box3().setFromObject(group);
    const center = box.getCenter(new THREE.Vector3());
    group.position.sub(center);
  };

  const getAtomColor = (index: number): number => {
    const colors = [0x1e90ff, 0xff6347, 0x32cd32, 0xffd700, 0x9370db];
    return colors[index % colors.length];
  };

  // Play/pause animation
  useEffect(() => {
    if (!isPlaying || !simulationData) return;

    const interval = setInterval(() => {
      setCurrentFrame(prev => {
        const next = prev + 1;
        if (next >= simulationData.trajectory.length) {
          setIsPlaying(false);
          return 0;
        }
        return next;
      });
    }, 100);

    return () => clearInterval(interval);
  }, [isPlaying, simulationData]);

  // Update structure when frame changes
  useEffect(() => {
    if (!sceneRef.current || !simulationData) return;

    const proteinGroup = sceneRef.current.children.find(
      child => child instanceof THREE.Group
    ) as THREE.Group;

    if (proteinGroup) {
      updateProteinStructure(proteinGroup, simulationData.trajectory[currentFrame]);
    }
  }, [currentFrame, simulationData]);

  if (!simulationData) {
    return (
      <div className="flex items-center justify-center h-96 bg-[#1a1a1a] rounded-xl border border-gray-800">
        <div className="text-center">
          <div className="text-4xl mb-4">⚗️</div>
          <p className="text-gray-500">No simulation data available</p>
          <p className="text-xs text-gray-600 mt-2">Run a Daytona simulation to see results</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* 3D Visualization */}
      <div className="bg-[#1a1a1a] rounded-xl border border-gray-800 p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold">Molecular Dynamics Trajectory</h3>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg text-sm transition-colors"
            >
              {isPlaying ? '⏸️ Pause' : '▶️ Play'}
            </button>
            <span className="text-sm text-gray-400">
              Frame {currentFrame + 1} / {simulationData.trajectory.length}
            </span>
          </div>
        </div>
        <div ref={mountRef} className="w-full h-96 bg-[#0a0a0a] rounded-lg" />
        <div className="mt-4">
          <input
            type="range"
            min={0}
            max={simulationData.trajectory.length - 1}
            value={currentFrame}
            onChange={(e) => setCurrentFrame(Number(e.target.value))}
            className="w-full"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>0 ns</span>
            <span>{simulationData.trajectory[currentFrame]?.time.toFixed(2)} ns</span>
            <span>{simulationData.trajectory[simulationData.trajectory.length - 1]?.time.toFixed(2)} ns</span>
          </div>
        </div>
      </div>

      {/* Analysis Plots */}
      <div className="bg-[#1a1a1a] rounded-xl border border-gray-800 p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold">Simulation Analysis</h3>
          <div className="flex gap-2">
            {(['rmsd', 'energy', 'gyration', 'secondary'] as const).map(plot => (
              <button
                key={plot}
                onClick={() => setSelectedPlot(plot)}
                className={`px-3 py-1 rounded-lg text-sm transition-colors ${
                  selectedPlot === plot
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                {plot.toUpperCase()}
              </button>
            ))}
          </div>
        </div>

        <div className="h-64 bg-[#0a0a0a] rounded-lg p-4">
          {selectedPlot === 'rmsd' && <PlotChart data={simulationData.plots.rmsd} label="RMSD (Å)" color="#3b82f6" />}
          {selectedPlot === 'energy' && <PlotChart data={simulationData.plots.energy} label="Total Energy (kJ/mol)" color="#10b981" />}
          {selectedPlot === 'gyration' && <PlotChart data={simulationData.plots.gyration} label="Radius of Gyration (Å)" color="#f59e0b" />}
          {selectedPlot === 'secondary' && <SecondaryStructurePlot data={simulationData.plots.secondary} />}
        </div>
      </div>

      {/* Summary Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-[#1a1a1a] rounded-xl border border-gray-800 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-sm font-medium text-gray-400">Stability Score</h4>
            <span className="text-2xl">🎯</span>
          </div>
          <p className="text-3xl font-bold text-white">
            {simulationData.summary.stabilityScore.toFixed(1)}
          </p>
          <p className="text-xs text-gray-500 mt-2">Out of 100</p>
          <div className="mt-4 w-full bg-gray-800 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-blue-500 to-green-500 h-2 rounded-full"
              style={{ width: `${simulationData.summary.stabilityScore}%` }}
            />
          </div>
        </div>

        <div className="bg-[#1a1a1a] rounded-xl border border-gray-800 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-sm font-medium text-gray-400">Binding Sites</h4>
            <span className="text-2xl">🔗</span>
          </div>
          <p className="text-3xl font-bold text-white">
            {simulationData.summary.bindingSites.length}
          </p>
          <div className="mt-2 space-y-1">
            {simulationData.summary.bindingSites.slice(0, 3).map((site, idx) => (
              <div key={idx} className="text-xs text-gray-500">
                {site.ligandType}: {site.affinity.toFixed(1)} kcal/mol
              </div>
            ))}
          </div>
        </div>

        <div className="bg-[#1a1a1a] rounded-xl border border-gray-800 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-sm font-medium text-gray-400">Folding Events</h4>
            <span className="text-2xl">📈</span>
          </div>
          <p className="text-3xl font-bold text-white">
            {simulationData.summary.foldingEvents.length}
          </p>
          <div className="mt-2 space-y-1">
            {simulationData.summary.foldingEvents.slice(0, 3).map((event, idx) => (
              <div key={idx} className="text-xs text-gray-500">
                {event.timestamp.toFixed(1)}ns: {event.eventType.replace('_', ' ')}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

// Simple plot component
function PlotChart({ data, label, color }: { data: Array<{x: number, y: number}>, label: string, color: string }) {
  const maxY = Math.max(...data.map(d => d.y));
  const minY = Math.min(...data.map(d => d.y));
  const range = maxY - minY;

  return (
    <div className="relative h-full">
      <div className="absolute top-0 left-0 text-xs text-gray-500">{label}</div>
      <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
        <polyline
          points={data.map((d, i) => `${(i / data.length) * 100},${100 - ((d.y - minY) / range) * 80 - 10}`).join(' ')}
          fill="none"
          stroke={color}
          strokeWidth="0.5"
        />
      </svg>
      <div className="absolute bottom-0 left-0 text-xs text-gray-500">{minY.toFixed(1)}</div>
      <div className="absolute top-0 right-0 text-xs text-gray-500">{maxY.toFixed(1)}</div>
    </div>
  );
}

// Secondary structure plot
function SecondaryStructurePlot({ data }: { data: Array<{x: number, helix: number, sheet: number, coil: number}> }) {
  return (
    <div className="relative h-full">
      <div className="absolute top-0 left-0 text-xs text-gray-500">Secondary Structure</div>
      <div className="flex flex-col h-full pt-6">
        {['helix', 'sheet', 'coil'].map((type, idx) => (
          <div key={type} className="flex-1 flex items-center gap-2">
            <span className="text-xs text-gray-500 w-12">{type}</span>
            <div className="flex-1 flex items-center">
              <svg className="w-full h-8" viewBox="0 0 100 10" preserveAspectRatio="none">
                <rect x="0" y="2" width="100" height="6" fill="#1a1a1a" />
                {data.map((d, i) => (
                  <rect
                    key={i}
                    x={(i / data.length) * 100}
                    y="2"
                    width={100 / data.length}
                    height="6"
                    fill={['#3b82f6', '#10b981', '#f59e0b'][idx]}
                    opacity={d[type as 'helix' | 'sheet' | 'coil']}
                  />
                ))}
              </svg>
            </div>
          </div>
        ))}
      </div>
      <div className="flex justify-between text-xs text-gray-500 mt-2">
        <span>0 ns</span>
        <span>{data[data.length - 1]?.x.toFixed(1)} ns</span>
      </div>
    </div>
  );
}