'use client';

import React, { useEffect, useState } from 'react';
import {
  ShieldCheck,
  Cpu,
  Database,
  ArrowRight,
  Layers,
  Sparkles,
  Info,
  CheckCircle2,
  FileCode2,
  Settings2,
  BarChart3,
  BookOpen
} from 'lucide-react';
import { getModelInfo } from '../../lib/api';
import { ModelInfoData } from '../../lib/types';

export function ModelInfoView() {
  const [modelInfo, setModelInfo] = useState<ModelInfoData | null>(null);

  useEffect(() => {
    getModelInfo().then(setModelInfo).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">

      <div>
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-bold tracking-tight text-white">Machine Learning System Architecture</h1>
          <span className="rounded-md bg-cyan-400/10 px-2 py-0.5 text-xs font-mono text-cyan-300 border border-cyan-400/20">
            MODEL SPECIFICATION
          </span>
        </div>
        <p className="mt-1 text-sm text-slate-400">
          Transparent overview of the ML inference pipeline, engineered physical features, and decision boundaries.
        </p>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-white">End-to-End Prediction Data Pipeline</h2>
          <span className="text-xs text-slate-400 font-mono">Input → Physics Features → ML → Rules</span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-6 gap-3 pt-2">
          {[
            { step: '1. Input Telemetry', desc: 'Solar, Wind, Load, Frequency, Voltage, Ramp', color: 'border-cyan-500/30 bg-cyan-500/5 text-cyan-300' },
            { step: '2. Preprocessing', desc: 'Unit conversion (MW, pu, Hz) & boundary checks', color: 'border-blue-500/30 bg-blue-500/5 text-blue-300' },
            { step: '3. Feature Engineering', desc: 'Inertia constant (H), Net demand, Excursion deltas', color: 'border-indigo-500/30 bg-indigo-500/5 text-indigo-300' },
            { step: '4. Python ML Model', desc: 'Scikit-learn Random Forest regression ensemble', color: 'border-purple-500/30 bg-purple-500/5 text-purple-300' },
            { step: '5. Decision Rules', desc: 'Risk categorization: LOW / MOD / HIGH / CRIT', color: 'border-amber-500/30 bg-amber-500/5 text-amber-300' },
            { step: '6. UI & Dispatches', desc: 'Real-time dashboard, history, and automated alerts', color: 'border-emerald-500/30 bg-emerald-500/5 text-emerald-300' },
          ].map((s, idx) => (
            <div key={idx} className={`rounded-xl border p-3.5 space-y-1.5 ${s.color}`}>
              <div className="text-xs font-bold font-mono">{s.step}</div>
              <p className="text-[11px] text-slate-400 leading-tight">{s.desc}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">

        <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Cpu className="h-4 w-4 text-cyan-400" />
            <span>Model Overview</span>
          </h2>

          <div className="space-y-3 text-xs">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
              <span className="text-slate-400">Model Name:</span>
              <span className="font-semibold text-white">GridSense Stability Ensemble</span>
            </div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
              <span className="text-slate-400">Task:</span>
              <span className="font-medium text-slate-200">Grid Stability Risk Prediction</span>
            </div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
              <span className="text-slate-400">Algorithm:</span>
              <span className="font-mono text-cyan-300">Physics-guided Random Forest Regressor</span>
            </div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
              <span className="text-slate-400">Output:</span>
              <span className="text-slate-200">Continuous Risk Score (0.00 - 1.00) & Categorization</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Training Dataset:</span>
              <span className="text-slate-300">Synthetic IEEE 39-Bus New England Dynamics</span>
            </div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Settings2 className="h-4 w-4 text-cyan-400" />
            <span>Operational Decision Rules & Actions</span>
          </h2>

          <div className="space-y-2 text-xs">
            {[
              { level: 'LOW', range: '0.00 - 0.34', color: 'text-emerald-400', action: 'Standard economic dispatch; normal telemetry polling.' },
              { level: 'MODERATE', range: '0.35 - 0.64', color: 'text-cyan-300', action: 'Elevate tie-line monitoring; prepare flexible spinning reserve.' },
              { level: 'HIGH', range: '0.65 - 0.79', color: 'text-amber-300', action: 'Dispatch active frequency regulation; command inverter VAR injection.' },
              { level: 'CRITICAL', range: '0.80 - 1.00', color: 'text-red-400', action: 'Emergency dispatch; activate BESS FFR; initiate renewable curtailment.' },
            ].map((rule) => (
              <div key={rule.level} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 space-y-1">
                <div className="flex items-center justify-between">
                  <span className={`font-bold ${rule.color}`}>{rule.level} RISK</span>
                  <span className="font-mono text-slate-400 text-[11px]">Score: {rule.range}</span>
                </div>
                <p className="text-[11px] text-slate-300">{rule.action}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
        <h2 className="text-base font-semibold text-white">Engineered Electrical Proxy Features</h2>
        <p className="text-xs text-slate-400">
          Raw measurements are transformed into physical stability sensitivities before ML ingestion:
        </p>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 text-xs">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
            <div className="font-semibold text-cyan-300">Renewable Penetration Ratio</div>
            <div className="font-mono text-[11px] text-slate-400 bg-slate-950 p-2 rounded-lg">
              (Solar + Wind) / Total Load Demand
            </div>
            <p className="text-[11px] text-slate-300 leading-relaxed">
              Measures percentage of system load served by non-synchronous inverter generation.
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
            <div className="font-semibold text-cyan-300">Net Demand (Duck Curve Index)</div>
            <div className="font-mono text-[11px] text-slate-400 bg-slate-950 p-2 rounded-lg">
              Total Load - (Solar + Wind)
            </div>
            <p className="text-[11px] text-slate-300 leading-relaxed">
              Defines residual generation that must be supplied by dispatchable synchronous plants.
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
            <div className="font-semibold text-cyan-300">System Rotational Inertia Proxy</div>
            <div className="font-mono text-[11px] text-slate-400 bg-slate-950 p-2 rounded-lg">
              H_base * (1.0 - 0.70 * Penetration)
            </div>
            <p className="text-[11px] text-slate-300 leading-relaxed">
              Quantifies kinetic rotational mass deficit and susceptibility to steep ROCOF transients.
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <BarChart3 className="h-4 w-4 text-cyan-400" />
            <span>Model Honesty & Benchmark Comparison</span>
          </h2>
          <span className="rounded bg-cyan-500/10 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-500/20">
            EVALUATION FINDING
          </span>
        </div>

        <div className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-4 text-xs text-slate-300 leading-relaxed space-y-2">
          <div className="font-semibold text-white">Why Linear Regression Outperformed Random Forest on this Synthetic Target:</div>
          <p>
            In reproducible benchmark testing against an untouched test set (<span className="font-mono text-cyan-300">N = 150</span>), simple <strong>Linear Regression achieved a lower MAE (0.0345) and RMSE (0.0459)</strong> with <strong>91.3% category accuracy</strong>, compared to the Random Forest Regressor prototype (<span className="font-mono text-cyan-300">MAE: 0.0449, RMSE: 0.0572, 83.3% accuracy</span>).
          </p>
          <p>
            <strong>Scientific Rationale:</strong> The underlying synthetic generator target function is predominantly linear in frequency deviation (4.2 * Delta f), voltage deviation (3.5 * Delta V), and ramp stress (0.35 * ramp), with piecewise linear penalty steps for penetration (&gt;0.70) and overgeneration. Because the physical relationship is near-linear, linear regression fits the continuous hyperplane with minimal variance, whereas an ensemble of axis-aligned decision tree splits produces slight quantization error along continuous gradients.
          </p>
        </div>

        <div className="grid gap-3 sm:grid-cols-3 text-xs">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-center">
            <span className="text-slate-400">Dummy Mean Predictor</span>
            <div className="mt-1 font-mono text-lg font-bold text-slate-400">MAE 0.1668</div>
            <span className="text-[10px] text-slate-500">56.7% Accuracy</span>
          </div>
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-center">
            <span className="text-emerald-300 font-semibold">Linear Regression Baseline</span>
            <div className="mt-1 font-mono text-lg font-bold text-emerald-400">MAE 0.0345</div>
            <span className="text-[10px] text-emerald-300/80">91.3% Accuracy (Lowest Error)</span>
          </div>
          <div className="rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-3 text-center">
            <span className="text-cyan-300 font-semibold">Random Forest Prototype</span>
            <div className="mt-1 font-mono text-lg font-bold text-cyan-400">MAE 0.0449</div>
            <span className="text-[10px] text-cyan-300/80">83.3% Accuracy (F1: 0.7762)</span>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-4">
        <h2 className="text-base font-semibold text-white flex items-center gap-2">
          <Layers className="h-4 w-4 text-cyan-400" />
          <span>Architectural Distinction: Numerical ML Model vs. Semantic RAG Assistant</span>
        </h2>

        <div className="grid gap-4 md:grid-cols-2 text-xs">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
            <div className="font-bold text-cyan-300 flex items-center gap-1.5">
              <Cpu className="h-4 w-4" />
              <span>Numerical ML Prediction Engine (:8000)</span>
            </div>
            <ul className="list-disc list-inside space-y-1 text-slate-300 text-[11px] leading-relaxed">
              <li><strong>Input:</strong> Vector of 7 raw physical measurements (MW, Hz, pu, %, MVAr).</li>
              <li><strong>Processing:</strong> Scikit-learn Random Forest Regressor &amp; Zod/Pydantic validation.</li>
              <li><strong>Output:</strong> Continuous risk score [0.05 - 0.98] and operational category.</li>
              <li><strong>Scope:</strong> Real-time quantitative risk scoring and threshold rule dispatching.</li>
            </ul>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
            <div className="font-bold text-purple-300 flex items-center gap-1.5">
              <BookOpen className="h-4 w-4" />
              <span>Semantic RAG Knowledge Assistant (:8001)</span>
            </div>
            <ul className="list-disc list-inside space-y-1 text-slate-300 text-[11px] leading-relaxed">
              <li><strong>Input:</strong> Natural language operator inquiries regarding power system phenomena.</li>
              <li><strong>Processing:</strong> Semantic chunk retriever over 20 indexed IEEE &amp; NERC sections.</li>
              <li><strong>Output:</strong> Grounded technical explanations citing specific regulatory standards.</li>
              <li><strong>Decoupled:</strong> Completely isolated from the numerical risk scoring path; never alters ML outputs.</li>
            </ul>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#0b1929] p-6 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Database className="h-4 w-4 text-cyan-400" />
            <span>Persistence Architecture: In-Memory Verified vs. PostgreSQL Status</span>
          </h2>
          <span className="rounded bg-amber-500/10 px-2 py-0.5 text-[10px] font-mono text-amber-300 border border-amber-500/20">
            POSTGRESQL NOT TESTED (IN-MEMORY VERIFIED)
          </span>
        </div>
        <p className="text-xs text-slate-300 leading-relaxed">
          <strong>Testing &amp; Verification Status:</strong> PostgreSQL was <strong>NOT tested against a live instance</strong> in this environment because neither Docker nor native PostgreSQL (<code className="font-mono text-cyan-300">psql</code>) is installed on the host machine. Instead, GridSense AI operates in a verified <strong>Zero-Dependency In-Memory Repository Mode</strong>.
        </p>
        <div className="grid gap-3 sm:grid-cols-2 text-xs">
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/5 p-3 space-y-1">
            <div className="font-semibold text-emerald-300">Verified: In-Memory Repository</div>
            <p className="text-[11px] text-slate-300 leading-relaxed">
              Fully operational out of the box with zero setup. State resets on process reboot (confirmed experimentally in test suite). History table displays <code className="font-mono text-amber-300">IN-MEMORY</code> (data is lost on restart).
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 space-y-1">
            <div className="font-semibold text-slate-300">Production Mode: PostgreSQL Connection</div>
            <p className="text-[11px] text-slate-400 leading-relaxed">
              Supported via the Repository Pattern in <code className="font-mono text-cyan-300">backend/src/db/postgresStore.js</code>. Automatically activates when <code className="font-mono text-cyan-300">DATABASE_URL</code> is defined in the environment.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
