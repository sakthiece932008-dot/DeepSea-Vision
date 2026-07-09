# DeepSea-Vision
An AI-Powered Underwater Image Enhancement System for Maritime Security multi AI agent system


```react
import React, { useState, useEffect, useRef } from 'react';
import { 
  Waves, Target, Droplet, Eye, Shield, Camera, Cpu, Layers, Lock, 
  Monitor, Server, Code, Github, Linkedin, Mail, User, Sun, Moon, 
  ChevronUp, Menu, X, Zap, CheckCircle, TrendingUp, Compass, 
  Crosshair, Map, Anchor, ImageIcon, Settings, Activity, FileCode2,
  BrainCircuit, Database, ArrowRight, Play, ExternalLink, Send, Info,
  Sparkles, Sliders, Timer, Award, GraduationCap, Building
} from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend, CartesianGrid
} from 'recharts';

// --- STYLES & NATIVE ANIMATIONS ---
const rawAnimations = `
  @keyframes floatUp {
    0% { transform: translateY(110vh) scale(1); opacity: 0; }
    10% { opacity: 0.6; }
    90% { opacity: 0.6; }
    100% { transform: translateY(-10vh) scale(1.6); opacity: 0; }
  }
  @keyframes ripple {
    0% { transform: scale(0.95); opacity: 0.5; }
    50% { transform: scale(1.05); opacity: 0.8; }
    100% { transform: scale(0.95); opacity: 0.5; }
  }
  .bubble-particle {
    position: absolute;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, rgba(34, 211, 238, 0.35) 0%, rgba(59, 130, 246, 0.05) 70%, rgba(255, 255, 255, 0.4) 100%);
    box-shadow: inset 0 0 4px rgba(255, 255, 255, 0.6), 0 2px 10px rgba(34, 211, 238, 0.15);
    pointer-events: none;
  }
  .ripple-glow {
    animation: ripple 4s ease-in-out infinite;
  }
`;

// --- DATA SOURCE ---
const metricsData = [
  { name: 'PSNR (dB)', Traditional: 17.2, DeepSeaVision: 29.4 },
  { name: 'SSIM (%)', Traditional: 58.0, DeepSeaVision: 94.2 },
  { name: 'UIQM (Quality)', Traditional: 1.1, DeepSeaVision: 4.8 },
  { name: 'UCIQE (Color)', Traditional: 0.38, DeepSeaVision: 0.81 },
];

const technologies = [
  { name: 'Python', desc: 'Core algorithm & model implementation backend', icon: FileCode2, color: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20' },
  { name: 'TensorFlow', desc: 'Deep CNN training and model execution framework', icon: BrainCircuit, color: 'text-orange-500 bg-orange-500/10 border-orange-500/20' },
  { name: 'OpenCV', desc: 'Real-time video I/O and fundamental image metrics calculation', icon: Camera, color: 'text-green-500 bg-green-500/10 border-green-500/20' },
  { name: 'Flask', desc: 'Lightweight RESTful API integration for ROV deployment', icon: Server, color: 'text-slate-400 bg-slate-400/10 border-slate-400/20' },
  { name: 'HTML5', desc: 'Semantic layout markup ensuring clean indexing structures', icon: Layers, color: 'text-orange-400 bg-orange-400/10 border-orange-400/20' },
  { name: 'CSS3', desc: 'Advanced responsive layouts and glassmorphic layers', icon: Monitor, color: 'text-blue-400 bg-blue-400/10 border-blue-400/20' },
  { name: 'JavaScript', desc: 'Frontend reactive client and data visualization logic', icon: Code, color: 'text-yellow-300 bg-yellow-300/10 border-yellow-300/20' },
  { name: 'Bootstrap', desc: 'Rapid initial layout prototyping and UI system elements', icon: Layers, color: 'text-purple-500 bg-purple-500/10 border-purple-500/20' },
  { name: 'GitHub', desc: 'Source control pipeline, backup, and collaborative code deployment', icon: Github, color: 'text-slate-200 bg-slate-200/10 border-slate-200/20' },
  { name: 'Deep Learning', desc: 'Multi-layer artificial neural networks for abstraction', icon: Cpu, color: 'text-cyan-400 bg-cyan-400/10 border-cyan-400/20' },
  { name: 'CNN', desc: 'Convolutional neural features tuned for spatial degradation recovery', icon: Database, color: 'text-indigo-400 bg-indigo-400/10 border-indigo-400/20' }
];

const features = [
  { title: "AI-Based Enhancement", desc: "Implicitly learns and reverses underwater physical light scattering models.", icon: BrainCircuit },
  { title: "Real-Time Processing", desc: "Runs at ultra-low latency (~16ms) making it perfect for real-time video feeds on active ROVs.", icon: Timer },
  { title: "Precision Color Correction", desc: "Selectively recovers highly absorbed wavelengths (especially the red and orange channels).", icon: Sparkles },
  { title: "Advanced Noise Reduction", desc: "Removes backscattering, particulate marine snow, and high-frequency sensor noise.", icon: Sliders },
  { title: "Dynamic Contrast Tuning", desc: "Expands the dynamic range to make shadowed or muddy targets clearly visible.", icon: Activity },
  { title: "High-Resolution Output", desc: "Maintains micro-details and textures up to full 4K UHD resolutions.", icon: Monitor },
  { title: "Secure Maritime Systems", desc: "Hardened API structure designed to integrate with military & naval intelligence ecosystems.", icon: Shield },
  { title: "Deep Learning Optimization", desc: "Compressed model weights ready for low-power edge compute units like NVIDIA Jetson.", icon: Cpu }
];

const applications = [
  { title: "Maritime Security", desc: "Securing national ports, harbors, and critical assets from sub-surface infiltration.", icon: Shield, badge: "Critical" },
  { title: "Naval Surveillance", desc: "Tactical intelligence collection and threat assessment for military fleets.", icon: Crosshair, badge: "Defense" },
  { title: "Underwater Robotics", desc: "Empowering Autonomous Underwater Vehicles (AUVs) with enhanced computer vision.", icon: Cpu, badge: "Robotics" },
  { title: "Marine Research", desc: "Enabling high-fidelity biological, ecological, and environmental observation.", icon: Eye, badge: "Scientific" },
  { title: "Ocean Exploration", desc: "Expanding visual bounds in pitch-black deep waters for manned/unmanned vessels.", icon: Compass, badge: "Exploration" },
  { title: "Search & Rescue", desc: "Quickly locating submerged vessels, missing cargo, and victims in high turbidity.", icon: Waves, badge: "Emergency" },
  { title: "Archaeology", desc: "Sifting through deep marine sediment visual feeds to document lost cultural heritage.", icon: Map, badge: "Heritage" },
  { title: "Environmental Monitoring", desc: "Tracking underwater pipelines, thermal discharges, and coral bleaching events.", icon: Droplet, badge: "Ecology" }
];

const futureScopes = [
  { title: "Live Video Pipeline", desc: "Integration of sub-millisecond hardware-accelerated video stream decoding directly at frame capture rate.", icon: Play },
  { title: "Drone Integration", desc: "Adapting light-weight models for aerial-marine hybrid drones mapping oceanic surfaces.", icon: Send },
  { title: "Edge AI Deployment", desc: "Direct embedding on low-power microcontrollers (FPGA, Jetson Nano) inside camera housings.", icon: Cpu },
  { title: "Autonomous Navigation", desc: "Linking output visual streams with path planning obstacle-avoidance AI models for AUVs.", icon: Anchor },
  { title: "Real-time Object Detection", desc: "Direct overlay of YOLO/SSD detectors on enhanced streams for instant marine threat recognition.", icon: Target },
  { title: "Cloud Monitoring Hub", desc: "Distributed remote dashboards enabling real-time global oceanic security metrics monitoring.", icon: Server }
];

// --- UTILITY COMPONENTS ---

const BackgroundBubbles = () => {
  const [bubbles, setBubbles] = useState([]);
  
  useEffect(() => {
    const bubbleArray = Array.from({ length: 20 }).map((_, idx) => {
      const size = Math.random() * 10 + 6;
      const left = Math.random() * 100;
      const duration = Math.random() * 12 + 10;
      const delay = Math.random() * 8;
      return { id: idx, size, left, duration, delay };
    });
    setBubbles(bubbleArray);
  }, []);

  return (
    <div className="absolute inset-0 pointer-events-none z-0 overflow-hidden">
      <style>{rawAnimations}</style>
      {bubbles.map((b) => (
        <div
          key={b.id}
          className="bubble-particle"
          style={{
            width: `${b.size}px`,
            height: `${b.size}px`,
            left: `${b.left}%`,
            bottom: `-20px`,
            animation: `floatUp ${b.duration}s linear ${b.delay}s infinite`,
          }}
        />
      ))}
    </div>
  );
};

const SectionHeader = ({ title, subtitle, centered = true }) => (
  <div className={`mb-16 ${centered ? 'text-center' : 'text-left'}`}>
    <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-600 dark:text-cyan-400 text-xs font-bold tracking-wider uppercase mb-3 shadow-inner">
      <Waves size={12} className="animate-pulse" />
      DEEPSEA AI SYSTEM
    </div>
    <h2 className="text-3xl md:text-5xl font-black tracking-tight text-slate-950 dark:text-white mt-1">
      {title}
    </h2>
    {subtitle && (
      <p className="mt-4 text-base md:text-lg text-slate-600 dark:text-slate-400 max-w-3xl mx-auto leading-relaxed">
        {subtitle}
      </p>
    )}
  </div>
);

// --- MAIN APP COMPONENT ---

export default function App() {
  const [darkMode, setDarkMode] = useState(true);
  const [loading, setLoading] = useState(true);
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [sliderVal, setSliderVal] = useState(50);
  const [contactSuccess, setContactSuccess] = useState(false);
  const [scrollProgress, setScrollProgress] = useState(0);
  
  // Drag refs
  const sliderContainerRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  // Form State
  const [formData, setFormData] = useState({ name: '', email: '', institution: '', github: '', linkedin: '', message: '' });

  useEffect(() => {
    // Initial loading setup
    const timer = setTimeout(() => setLoading(false), 1200);
    
    const handleScroll = () => {
      setScrolled(window.scrollY > 40);
      
      const totalScroll = document.documentElement.scrollHeight - window.innerHeight;
      if (totalScroll > 0) {
        setScrollProgress((window.scrollY / totalScroll) * 100);
      }
    };

    window.addEventListener('scroll', handleScroll);
    return () => {
      clearTimeout(timer);
      window.removeEventListener('scroll', handleScroll);
    };
  }, []);

  useEffect(() => {
    const rootClass = document.documentElement.classList;
    if (darkMode) {
      rootClass.add('dark');
    } else {
      rootClass.remove('dark');
    }
  }, [darkMode]);

  // Touch and Mouse handlers
  const handleMove = (clientX) => {
    if (!sliderContainerRef.current) return;
    const rect = sliderContainerRef.current.getBoundingClientRect();
    const x = clientX - rect.left;
    const percentage = Math.min(Math.max((x / rect.width) * 100, 0), 100);
    setSliderVal(percentage);
  };

  const submitContactForm = (e) => {
    e.preventDefault();
    setContactSuccess(true);
    setTimeout(() => {
      setContactSuccess(false);
      setFormData({ name: '', email: '', institution: '', github: '', linkedin: '', message: '' });
    }, 3000);
  };

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  if (loading) {
    return (
      <div className="h-screen w-full bg-slate-950 flex flex-col items-center justify-center text-white relative overflow-hidden">
        <BackgroundBubbles />
        <div className="relative z-10 flex flex-col items-center">
          <div className="w-20 h-20 mb-6 flex items-center justify-center rounded-3xl bg-gradient-to-tr from-cyan-500 via-blue-600 to-indigo-600 shadow-[0_0_40px_rgba(34,211,238,0.4)] ripple-glow">
            <Waves size={40} className="text-white" />
          </div>
          <h1 className="text-2xl font-black tracking-[0.3em] bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
            DEEPSEA VISION
          </h1>
          <p className="text-xs text-slate-400 mt-2 tracking-widest uppercase animate-pulse">
            Configuring Maritime Neural Engines...
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className={`min-h-screen transition-colors duration-300 relative selection:bg-cyan-500 selection:text-white ${darkMode ? 'bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900'}`}>
      
      {/* Scroll Progress Bar */}
      <div 
        className="fixed top-0 left-0 h-1 bg-gradient-to-r from-cyan-400 via-blue-500 to-indigo-600 z-50 transition-all duration-100" 
        style={{ width: `${scrollProgress}%` }} 
      />
      
      {/* Glow Backdrops */}
      <div className="fixed inset-0 pointer-events-none z-0">
        <div className="absolute top-0 left-1/4 w-[400px] h-[400px] bg-cyan-500/10 dark:bg-cyan-500/5 rounded-full blur-[120px]" />
        <div className="absolute bottom-1/4 right-1/4 w-[500px] h-[500px] bg-blue-600/10 dark:bg-blue-600/5 rounded-full blur-[150px]" />
      </div>

      <BackgroundBubbles />

      {/* HEADER NAVIGATION */}
      <nav className={`fixed top-0 left-0 right-0 z-40 transition-all duration-300 ${scrolled ? 'py-3 bg-white/80 dark:bg-slate-950/80 backdrop-blur-xl border-b border-slate-200/50 dark:border-slate-800/50 shadow-lg' : 'py-6 bg-transparent'}`}>
        <div className="container mx-auto px-6 max-w-7xl flex items-center justify-between">
          <a href="#" className="flex items-center gap-2 group">
            <div className="p-2.5 rounded-xl bg-gradient-to-tr from-cyan-500 to-blue-600 text-white shadow-md shadow-cyan-500/20 transition-transform duration-300 hover:scale-110">
              <Waves size={20} />
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-black tracking-wider bg-clip-text text-transparent bg-gradient-to-r from-cyan-600 to-blue-600 dark:from-cyan-400 dark:to-blue-500">DEEPSEA VISION</span>
              <span className="text-[9px] font-bold text-slate-400 dark:text-slate-500 tracking-widest uppercase">Maritime AI Defense</span>
            </div>
          </a>

          {/* DESKTOP NAV LINKS */}
          <div className="hidden lg:flex items-center gap-8">
            {['About', 'Objectives', 'Architecture', 'Workflow', 'Features', 'Applications', 'Results'].map((section) => (
              <a 
                key={section} 
                href={`#${section.toLowerCase()}`}
                className="text-xs font-bold tracking-wider uppercase text-slate-600 hover:text-cyan-600 dark:text-slate-300 dark:hover:text-cyan-400 transition-colors"
              >
                {section}
              </a>
            ))}
          </div>

          <div className="hidden lg:flex items-center gap-4">
            <button 
              onClick={() => setDarkMode(!darkMode)}
              className="p-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors shadow-sm"
            >
              {darkMode ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <a 
              href="#contact" 
              className="px-5 py-2.5 text-xs font-bold tracking-wider uppercase rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white shadow-md shadow-cyan-500/20 transition-all transform hover:-translate-y-0.5"
            >
              Contact AI Team
            </a>
          </div>

          {/* MOBILE TOGGLE */}
          <div className="flex items-center gap-3 lg:hidden">
            <button 
              onClick={() => setDarkMode(!darkMode)}
              className="p-2 rounded-lg border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300"
            >
              {darkMode ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <button 
              onClick={() => setMobileOpen(!mobileOpen)}
              className="p-2 rounded-lg border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300"
            >
              {mobileOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </nav>

      {/* MOBILE NAV PANEL */}
      {mobileOpen && (
        <div className="fixed top-[73px] left-0 right-0 z-30 bg-white/95 dark:bg-slate-950/95 backdrop-blur-2xl border-b border-slate-200 dark:border-slate-800 p-6 shadow-xl lg:hidden flex flex-col gap-4">
          {['About', 'Objectives', 'Architecture', 'Workflow', 'Features', 'Applications', 'Results'].map((section) => (
            <a 
              key={section} 
              href={`#${section.toLowerCase()}`}
              onClick={() => setMobileOpen(false)}
              className="text-sm font-bold tracking-wider uppercase text-slate-700 dark:text-slate-300 py-2 border-b border-slate-100 dark:border-slate-900"
            >
              {section}
            </a>
          ))}
          <a 
            href="#contact" 
            onClick={() => setMobileOpen(false)}
            className="w-full text-center py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 text-white text-sm font-bold uppercase tracking-wider"
          >
            Contact Team
          </a>
        </div>
      )}

      {/* SECTION 1: HERO SECTION */}
      <header className="relative min-h-screen flex items-center justify-center pt-24 pb-16 overflow-hidden">
        <div className="container mx-auto px-6 max-w-7xl relative z-10 grid lg:grid-cols-12 gap-12 items-center">
          
          <div className="lg:col-span-7 flex flex-col text-left">
            <div className="inline-flex items-center gap-2 max-w-max px-3.5 py-1.5 rounded-full bg-cyan-500/10 dark:bg-cyan-500/5 border border-cyan-500/20 text-cyan-600 dark:text-cyan-400 text-xs font-bold uppercase tracking-widest mb-6">
              <Anchor size={14} className="text-cyan-500 animate-spin-slow" />
              Navy & Maritime Defense Intelligence
            </div>
            
            <h1 className="text-4xl md:text-6xl xl:text-7xl font-black tracking-tight leading-tight">
              DEEPSEA VISION <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500">
                AI Underwater Enhancement
              </span>
            </h1>

            <p className="mt-6 text-lg md:text-xl text-slate-700 dark:text-slate-300 leading-relaxed max-w-2xl">
              Enhancing underwater visibility using Artificial Intelligence and Deep Learning to improve maritime surveillance, underwater exploration, and security operations.
            </p>

            <div className="mt-10 flex flex-col sm:flex-row gap-4 items-center">
              <a 
                href="#about" 
                className="w-full sm:w-auto px-8 py-4 rounded-2xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-bold tracking-wider uppercase text-xs flex items-center justify-center gap-2.5 shadow-lg shadow-cyan-500/20 transform hover:-translate-y-1 transition-all duration-300"
              >
                <Play size={16} /> Explore Project
              </a>
              <a 
                href="#results" 
                className="w-full sm:w-auto px-8 py-4 rounded-2xl border-2 border-slate-300 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-900 font-bold tracking-wider uppercase text-xs flex items-center justify-center gap-2.5 text-slate-800 dark:text-slate-200 transition-all duration-300 transform hover:-translate-y-1"
              >
                View Simulator <Sliders size={16} />
              </a>
            </div>
          </div>

          {/* HERO GRAPHIC: INTERACTIVE MINI PREVIEW */}
          <div className="lg:col-span-5 relative">
            <div className="w-full aspect-square md:max-w-md lg:max-w-none mx-auto rounded-3xl p-4 bg-white/30 dark:bg-slate-900/30 backdrop-blur-xl border border-slate-200/50 dark:border-slate-800/50 shadow-2xl relative">
              <div className="absolute top-2 left-6 bg-slate-900/80 text-white text-[10px] uppercase tracking-widest font-bold px-3 py-1 rounded-full border border-cyan-500/30 z-20">
                AC