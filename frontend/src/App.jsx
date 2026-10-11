import React, { useState, useEffect, useCallback, useRef } from 'react';

// API base URL
const API_BASE = import.meta.env.VITE_API_URL || '/api';

function resolveWebSocketUrl() {
  const configuredUrl = import.meta.env.VITE_WS_URL?.trim();

  if (configuredUrl) {
    if (configuredUrl.startsWith('http://')) return configuredUrl.replace('http://', 'ws://');
    if (configuredUrl.startsWith('https://')) return configuredUrl.replace('https://', 'wss://');
    if (configuredUrl.startsWith('/')) {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      return `${protocol}//${window.location.host}${configuredUrl}`;
    }
    return configuredUrl;
  }

  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}/ws`;
}

const WS_URL = resolveWebSocketUrl();

// ============ Hook: useWebSocket ============
function useWebSocket(onMessage) {
  const ws = useRef(null);
  const reconnectTimer = useRef(null);
  const [connected, setConnected] = useState(false);
  const onMessageRef = useRef(onMessage);
  onMessageRef.current = onMessage;

  useEffect(() => {
    let unmounted = false;

    const connect = () => {
      if (unmounted) return;
      ws.current = new WebSocket(WS_URL);
      
      ws.current.onopen = () => {
        if (unmounted) return;
        setConnected(true);
        console.log('WebSocket connected');
      };
      
      ws.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          onMessageRef.current(data);
        } catch (e) {
          console.error('WS parse error:', e);
        }
      };
      
      ws.current.onclose = () => {
        if (unmounted) return;
        setConnected(false);
        console.log('WebSocket disconnected, reconnecting...');
        reconnectTimer.current = setTimeout(connect, 3000);
      };
      
      ws.current.onerror = () => {
        ws.current?.close();
      };
    };

    connect();
    
    return () => {
      unmounted = true;
      clearTimeout(reconnectTimer.current);
      ws.current?.close();
    };
  }, []);

  return { connected };
}

// ============ Utility Functions ============
function formatNumber(num) {
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
  if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
  return num?.toString() || '0';
}

function getColorClasses(color) {
  switch (color) {
    case 'green': return 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
    case 'yellow': return 'bg-amber-500/20 text-amber-400 border-amber-500/30';
    case 'red': return 'bg-red-500/20 text-red-400 border-red-500/30';
    default: return 'bg-gray-500/20 text-gray-400 border-gray-500/30';
  }
}

function getDotColor(color) {
  switch (color) {
    case 'green': return 'bg-emerald-400';
    case 'yellow': return 'bg-amber-400';
    case 'red': return 'bg-red-400';
    default: return 'bg-gray-400';
  }
}

function getProviderColor(provider) {
  const colors = {
    'OpenRouter': 'from-blue-500 to-cyan-500',
    'Groq': 'from-orange-500 to-red-500',
    'Google AI Studio': 'from-blue-400 to-green-400',
    'HuggingFace': 'from-yellow-500 to-orange-500',
    'GitHub Models': 'from-gray-400 to-purple-500',
    'Cloudflare Workers AI': 'from-orange-400 to-amber-500',
    'Together AI': 'from-green-400 to-teal-500',
    'Fireworks AI': 'from-red-500 to-orange-500',
    'Cerebras': 'from-purple-500 to-pink-500',
  };
  return colors[provider] || 'from-gray-500 to-gray-600';
}

// ============ Components ============

function Badge({ children, color, className = '' }) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${getColorClasses(color)} ${className}`}>
      {children}
    </span>
  );
}

function Dot({ color }) {
  return <span className={`inline-block w-2 h-2 rounded-full ${getDotColor(color)}`}></span>;
}

function ScoreBar({ score, color }) {
  return (
    <div className="flex items-center gap-2">
      <div className="w-16 h-2 bg-dark-600 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ${
            color === 'green' ? 'bg-emerald-500' :
            color === 'yellow' ? 'bg-amber-500' : 'bg-red-500'
          }`}
          style={{ width: `${Math.min(score, 100)}%` }}
        />
      </div>
      <span className="text-xs font-medium text-gray-400 w-8">{score.toFixed(0)}</span>
    </div>
  );
}

function StatCard({ label, value, icon, color = 'blue' }) {
  const colorMap = {
    blue: 'from-blue-500/20 to-blue-600/10 border-blue-500/20',
    green: 'from-emerald-500/20 to-emerald-600/10 border-emerald-500/20',
    purple: 'from-purple-500/20 to-purple-600/10 border-purple-500/20',
    orange: 'from-orange-500/20 to-orange-600/10 border-orange-500/20',
  };
  
  return (
    <div className={`bg-gradient-to-br ${colorMap[color]} border rounded-xl p-4 backdrop-blur-sm`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-400 text-sm">{label}</p>
          <p className="text-2xl font-bold text-white mt-1">{value}</p>
        </div>
        <span className="text-3xl">{icon}</span>
      </div>
    </div>
  );
}

function FilterChip({ label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`px-3 py-1.5 rounded-full text-sm font-medium transition-all ${
        active
          ? 'bg-blue-500/30 text-blue-300 border border-blue-500/50'
          : 'bg-dark-600 text-gray-400 border border-dark-500 hover:border-gray-500'
      }`}
    >
      {label}
    </button>
  );
}

function LoadingSpinner() {
  return (
    <div className="flex items-center justify-center py-20">
      <div className="relative">
        <div className="w-12 h-12 border-4 border-dark-600 border-t-blue-500 rounded-full animate-spin"></div>
      </div>
    </div>
  );
}

function ScrapeOverlay({ progress }) {
  return (
    <div className="fixed inset-0 z-50 bg-dark-900/85 backdrop-blur-sm flex items-center justify-center px-4">
      <div className="w-full max-w-md rounded-2xl border border-dark-500 bg-dark-800/95 p-6 shadow-2xl shadow-black/50">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-full border-4 border-dark-600 border-t-blue-500 animate-spin"></div>
          <div>
            <p className="text-lg font-semibold text-white">Refreshing leaderboard</p>
            <p className="text-sm text-gray-400">Scanning live provider data</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="rounded-xl border border-dark-600 bg-dark-700/60 p-3">
            <p className="text-xs uppercase tracking-wide text-gray-500">LLMs scanned</p>
            <p className="mt-1 text-3xl font-bold text-white">{progress.totalModels}</p>
          </div>
          <div className="rounded-xl border border-dark-600 bg-dark-700/60 p-3">
            <p className="text-xs uppercase tracking-wide text-gray-500">Providers done</p>
            <p className="mt-1 text-3xl font-bold text-white">
              {progress.completedProviders}/{progress.totalProviders || '...'}
            </p>
          </div>
        </div>

        <div className="rounded-xl border border-blue-500/20 bg-blue-500/10 px-3 py-2 text-sm text-blue-200">
          {progress.currentProvider
            ? `Currently checking ${progress.currentProvider}`
            : 'Preparing provider scan...'}
        </div>
      </div>
    </div>
  );
}

function ModelRow({ model, rank }) {
  return (
    <tr className="border-b border-dark-600/50 hover:bg-dark-700/50 transition-colors">
      <td className="px-4 py-3 text-center">
        <span className={`inline-flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold ${
          rank === 1 ? 'bg-amber-500/20 text-amber-400' :
          rank === 2 ? 'bg-gray-400/20 text-gray-300' :
          rank === 3 ? 'bg-orange-700/20 text-orange-400' :
          'text-gray-500'
        }`}>
          {rank}
        </span>
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          <div className={`w-2 h-8 rounded-full bg-gradient-to-b ${getProviderColor(model.provider)}`}></div>
          <div>
            <p className="font-medium text-white text-sm">{model.display_name}</p>
            <p className="text-xs text-gray-500">{model.provider}</p>
          </div>
        </div>
      </td>
      <td className="px-4 py-3">
        <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-lg border text-sm font-semibold ${getColorClasses(model.score_color)}`}>
          <Dot color={model.score_color} />
          {model.score.toFixed(1)}
        </div>
      </td>
      <td className="px-4 py-3">
        <ScoreBar score={model.score_context} color={model.context_color} />
      </td>
      <td className="px-4 py-3">
        <span className="text-sm font-medium text-gray-300">{formatNumber(model.context_window)}</span>
      </td>
      <td className="px-4 py-3">
        <Badge color={model.rpm_color}>{model.rpm}/min</Badge>
      </td>
      <td className="px-4 py-3">
        <ScoreBar score={model.score_rate_limit} color={model.rpm_color} />
      </td>
      <td className="px-4 py-3">
        <ScoreBar score={model.score_agentic} color={model.score_agentic >= 70 ? 'green' : model.score_agentic >= 40 ? 'yellow' : 'red'} />
      </td>
      <td className="px-4 py-3">
        <ScoreBar score={model.score_coding} color={model.score_coding >= 70 ? 'green' : model.score_coding >= 40 ? 'yellow' : 'red'} />
      </td>
      <td className="px-4 py-3">
        <div className="flex flex-wrap gap-1">
          {model.tool_calling && <Badge color="green" className="text-[10px]">🔧 Tools</Badge>}
          {model.reasoning && <Badge color="purple" className="text-[10px]">🧠 Reason</Badge>}
          {model.multimodal && <Badge color="blue" className="text-[10px]">🎭 Multi</Badge>}
          {model.vision && <Badge color="yellow" className="text-[10px]">👁 Vision</Badge>}
          {model.code_gen && <Badge color="green" className="text-[10px]">💻 Code</Badge>}
          {model.audio && <Badge color="orange" className="text-[10px]">🔊 Audio</Badge>}
          {model.json_mode && <Badge color="blue" className="text-[10px]">📋 JSON</Badge>}
        </div>
      </td>
      <td className="px-4 py-3">
        {model.model_url ? (
          <a
            href={model.model_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-blue-400 hover:text-blue-300 text-xs font-medium transition-colors"
          >
            Visit →
          </a>
        ) : (
          <span className="text-gray-600 text-xs">—</span>
        )}
      </td>
    </tr>
  );
}

function SortHeader({ label, field, currentSort, currentOrder, onSort }) {
  const isActive = currentSort === field;
  
  return (
    <th
      className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase tracking-wider cursor-pointer hover:text-white transition-colors select-none"
      onClick={() => onSort(field)}
    >
      <div className="flex items-center gap-1">
        {label}
        {isActive && (
          <span className="text-blue-400">
            {currentOrder === 'desc' ? '↓' : '↑'}
          </span>
        )}
      </div>
    </th>
  );
}

// ============ Main App ============
export default function App() {
  const [models, setModels] = useState([]);
  const [stats, setStats] = useState(null);
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [scraping, setScraping] = useState(false);
  
  // Filters
  const [filterProvider, setFilterProvider] = useState('');
  
  // Sorting
  const [sortBy, setSortBy] = useState('score');
  const [sortOrder, setSortOrder] = useState('desc');
  
  // Search
  const [search, setSearch] = useState('');
  
  // Notification
  const [notification, setNotification] = useState(null);
  const [scrapeProgress, setScrapeProgress] = useState({
    totalModels: 0,
    completedProviders: 0,
    totalProviders: 0,
    currentProvider: '',
  });

  // Custom weights
  const [weights, setWeights] = useState({ context_window: 25, rate_limit: 30, agentic: 25, coding: 20 });
  const [useCustomWeights, setUseCustomWeights] = useState(false);
  const [showAlgorithm, setShowAlgorithm] = useState(false);
  const [showHelp, setShowHelp] = useState(false);
  const helpRef = useRef(null);

  // Fetch models
  const fetchModels = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      if (filterProvider) params.set('provider', filterProvider);
      params.set('sort_by', sortBy);
      params.set('sort_order', sortOrder);
      params.set('limit', '200');
      
      const res = await fetch(`${API_BASE}/models?${params}`);
      const data = await res.json();
      
      // Apply client-side search
      let filtered = data.models;
      if (search) {
        const s = search.toLowerCase();
        filtered = filtered.filter(m =>
          m.display_name.toLowerCase().includes(s) ||
          m.model_id.toLowerCase().includes(s) ||
          m.provider.toLowerCase().includes(s)
        );
      }
      
      setModels(filtered);
    } catch (err) {
      console.error('Failed to fetch models:', err);
    }
  }, [filterProvider, sortBy, sortOrder, search]);

  // Fetch stats
  const fetchStats = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/stats`);
      const data = await res.json();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    }
  }, []);

  // Fetch providers
  const fetchProviders = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/providers`);
      const data = await res.json();
      setProviders(data.providers);
    } catch (err) {
      console.error('Failed to fetch providers:', err);
    }
  }, []);

  // Fetch custom-ranked models
  const fetchCustomRanking = useCallback(async () => {
    try {
      const params = new URLSearchParams({
        context_window: (weights.context_window / 100).toFixed(2),
        rate_limit: (weights.rate_limit / 100).toFixed(2),
        agentic: (weights.agentic / 100).toFixed(2),
        coding: (weights.coding / 100).toFixed(2),
      });
      const res = await fetch(`${API_BASE}/rank?${params}`);
      const data = await res.json();
      if (data.models) {
        // Apply client-side search
        let filtered = data.models;
        if (search) {
          const s = search.toLowerCase();
          filtered = filtered.filter(m =>
            m.display_name.toLowerCase().includes(s) ||
            m.model_id.toLowerCase().includes(s) ||
            m.provider.toLowerCase().includes(s)
          );
        }
        setModels(filtered);
      }
    } catch (err) {
      console.error('Failed to fetch custom ranking:', err);
    }
  }, [weights, search]);

  // Handle weight change with proportional redistribution to keep sum=100%
  const handleWeightChange = (key, newValue) => {
    const keys = Object.keys(weights);
    const oldValue = weights[key];
    const delta = newValue - oldValue;
    
    const otherKeys = keys.filter(k => k !== key);
    const otherTotal = otherKeys.reduce((sum, k) => sum + weights[k], 0);
    
    let newWeights = { ...weights, [key]: newValue };
    
    if (otherTotal === 0) {
      // All others are 0, distribute delta equally
      const perSlider = delta / otherKeys.length;
      otherKeys.forEach(k => {
        newWeights[k] = Math.max(0, Math.round(weights[k] - perSlider));
      });
    } else {
      // Distribute delta proportionally based on current values
      otherKeys.forEach(k => {
        const proportion = weights[k] / otherTotal;
        newWeights[k] = Math.max(0, Math.round(weights[k] - delta * proportion));
      });
    }
    
    // Fix rounding drift to ensure exact sum = 100
    const sum = Object.values(newWeights).reduce((a, b) => a + b, 0);
    if (sum !== 100) {
      const drift = sum - 100;
      // Apply correction to the largest other slider
      const biggest = otherKeys.sort((a, b) => newWeights[b] - newWeights[a])[0];
      if (biggest) {
        newWeights[biggest] = Math.max(0, newWeights[biggest] - drift);
      }
    }
    
    // Final safety: if any slider went negative, re-clamp and redistribute
    let clamped = {};
    keys.forEach(k => { clamped[k] = Math.max(0, Math.min(100, newWeights[k])); });
    
    const clampedSum = Object.values(clamped).reduce((a, b) => a + b, 0);
    if (clampedSum !== 100 && otherTotal > 0) {
      // Need to adjust - give remaining to largest other slider
      const remaining = 100 - clamped[key];
      const biggest = otherKeys.sort((a, b) => clamped[b] - clamped[a])[0];
      if (biggest) {
        // Recalculate others proportionally to fill the gap
        const otherSum = otherKeys.reduce((s, k) => s + clamped[k], 0);
        if (otherSum > 0) {
          otherKeys.forEach(k => {
            clamped[k] = Math.max(0, Math.round(remaining * (clamped[k] / otherSum)));
          });
        }
        // Second pass rounding fix
        const finalSum = Object.values(clamped).reduce((a, b) => a + b, 0);
        if (finalSum !== 100) {
          clamped[biggest] = Math.max(0, clamped[biggest] + (100 - finalSum));
        }
      }
    }
    
    setWeights(clamped);
  };

  // Reset weights to default
  const resetWeights = () => {
    setWeights({ context_window: 25, rate_limit: 30, agentic: 25, coding: 20 });
  };

  const weightTotal = weights.context_window + weights.rate_limit + weights.agentic + weights.coding;

  // Toggle custom weights
  const toggleCustomWeights = () => {
    setUseCustomWeights(!useCustomWeights);
    if (!useCustomWeights) {
      fetchCustomRanking();
    } else {
      fetchModels();
    }
  };

  // Initial load
  useEffect(() => {
    const load = async () => {
      setLoading(true);
      await Promise.all([fetchModels(), fetchStats(), fetchProviders()]);
      setLoading(false);
    };
    load();
  }, []);

  // Refresh on filter/sort change
  useEffect(() => {
    if (!loading) fetchModels();
  }, [filterProvider, sortBy, sortOrder, search, loading, fetchModels]);

  // Re-rank when custom weights change
  useEffect(() => {
    if (useCustomWeights && !loading) {
      fetchCustomRanking();
    }
  }, [weights, useCustomWeights, loading, fetchCustomRanking]);

  // WebSocket for real-time updates
  const handleWSMessage = useCallback((msg) => {
    if (msg.type === 'scrape_progress') {
      setScraping(true);
      setScrapeProgress({
        totalModels: msg.data?.total_models || 0,
        completedProviders: msg.data?.completed_providers || 0,
        totalProviders: msg.data?.total_providers || 0,
        currentProvider: msg.data?.current_provider || '',
      });
      setNotification({
        type: 'info',
        message: `Scanned ${msg.data?.total_models || 0} LLMs so far${msg.data?.current_provider ? ` • ${msg.data.current_provider}` : ''}`,
      });
      return;
    }

    if (msg.type === 'scrape_complete') {
      setNotification({ type: 'success', message: `Scraping complete! Found ${msg.data?.total_models || 'new'} models.` });
      setScrapeProgress({
        totalModels: msg.data?.total_models || 0,
        completedProviders: msg.data?.total_providers || 0,
        totalProviders: msg.data?.total_providers || 0,
        currentProvider: '',
      });
      fetchModels();
      fetchStats();
      fetchProviders();
      setScraping(false);
      setTimeout(() => setNotification(null), 5000);
    }
  }, [fetchModels, fetchStats, fetchProviders]);
  
  const { connected } = useWebSocket(handleWSMessage);

  // Close help popover when clicking outside
  useEffect(() => {
    if (!showHelp) return;
    const handler = (e) => {
      if (helpRef.current && !helpRef.current.contains(e.target)) {
        setShowHelp(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, [showHelp]);

  // Trigger scrape
  const triggerScrape = async () => {
    setScraping(true);
    setScrapeProgress({
      totalModels: 0,
      completedProviders: 0,
      totalProviders: providers.length,
      currentProvider: '',
    });
    setNotification({ type: 'info', message: 'Scraping in progress...' });
    try {
      const response = await fetch(`${API_BASE}/scrape`, { method: 'POST' });
      if (!response.ok) {
        throw new Error(`Scrape request failed with status ${response.status}`);
      }
    } catch (err) {
      setNotification({ type: 'error', message: 'Scrape failed!' });
      setScraping(false);
    }
  };

  // Handle sort
  const handleSort = (field) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'desc' ? 'asc' : 'desc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
  };

  return (
    <div className="min-h-screen p-4 md:p-6 lg:p-8 max-w-[1600px] mx-auto">
      {scraping && <ScrapeOverlay progress={scrapeProgress} />}
      {/* Header */}
      <header className="mb-8">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h1 className="text-3xl md:text-4xl font-bold bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
              Free LLM Leaderboard
            </h1>
            <p className="text-gray-400 mt-1">Real-time rankings of free LLM providers and models</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 text-sm">
              <span className={`w-2 h-2 rounded-full ${connected ? 'bg-emerald-400 badge-live' : 'bg-red-400'}`}></span>
              <span className="text-gray-400">{connected ? 'Live' : 'Offline'}</span>
            </div>
            <button
              onClick={triggerScrape}
              disabled={scraping}
              className={`px-4 py-2 rounded-lg font-medium text-sm transition-all flex items-center gap-2 ${
                scraping
                  ? 'bg-dark-600 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-500 to-purple-500 text-white hover:from-blue-600 hover:to-purple-600 shadow-lg shadow-blue-500/25'
              }`}
            >
              {scraping ? (
                <>
                  <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" opacity="0.25"/><path d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" fill="currentColor"/></svg>
                  {scrapeProgress.totalModels > 0 ? `Scanning ${scrapeProgress.totalModels} LLMs...` : 'Scraping...'}
                </>
              ) : (
                <>
                  🔄 Refresh Data
                </>
              )}
            </button>
            <a
              href={`${API_BASE}/export/csv`}
              className="px-4 py-2 rounded-lg font-medium text-sm bg-dark-700 text-gray-300 border border-dark-500 hover:border-gray-500 transition-all"
            >
              📥 Export CSV
            </a>
            <a
              href={`${API_BASE}/export/json`}
              className="px-4 py-2 rounded-lg font-medium text-sm bg-dark-700 text-gray-300 border border-dark-500 hover:border-gray-500 transition-all"
            >
              📋 Export JSON
            </a>
          </div>
        </div>
      </header>

      {/* Notification */}
      {notification && (
        <div className={`mb-4 p-3 rounded-lg border text-sm font-medium flex items-center gap-2 ${
          notification.type === 'success' ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400' :
          notification.type === 'error' ? 'bg-red-500/10 border-red-500/30 text-red-400' :
          'bg-blue-500/10 border-blue-500/30 text-blue-400'
        }`}>
          {notification.message}
        </div>
      )}

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4 mb-6">
          <StatCard label="Total Models" value={stats.total_models} icon="🤖" color="blue" />
          <StatCard label="Providers" value={stats.total_providers} icon="🏢" color="purple" />
          <StatCard label="Tool Calling" value={stats.tool_calling_models} icon="🔧" color="green" />
          <StatCard label="Reasoning" value={stats.reasoning_models} icon="🧠" color="orange" />
          {models.length > 0 && (
            <StatCard
              label="Top Model"
              value={models[0].display_name.split(' ').slice(0, 2).join(' ')}
              icon="🏆"
              color="green"
            />
          )}
        </div>
      )}

      {/* Scoring Algorithm & Weight Sliders */}
      <div className="bg-dark-800/50 border border-dark-600 rounded-xl p-4 mb-6">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowAlgorithm(!showAlgorithm)}
              className="flex items-center gap-2 text-sm font-semibold text-gray-300 hover:text-white transition-colors"
            >
              <span>{showAlgorithm ? '▼' : '▶'}</span>
              📊 Scoring Algorithm
            </button>
            <div className="relative" ref={helpRef}>
              <button
                onClick={() => setShowHelp(!showHelp)}
                className="w-5 h-5 rounded-full bg-dark-600 border border-dark-500 text-gray-400 hover:text-white hover:border-gray-400 text-xs font-bold flex items-center justify-center transition-all cursor-pointer"
                title="What do these mean?"
              >
                ?
              </button>
              {showHelp && (
                <div className="absolute left-0 top-7 z-50 w-80 bg-dark-800 border border-dark-500 rounded-xl shadow-2xl shadow-black/50 p-4 space-y-3">
                  <div className="flex items-center justify-between mb-1">
                    <h4 className="text-sm font-bold text-white">What does each score mean?</h4>
                    <button onClick={() => setShowHelp(false)} className="text-gray-500 hover:text-white text-xs">✕</button>
                  </div>
                  <div className="space-y-3 text-xs">
                    <div className="flex gap-2">
                      <span className="text-blue-400 text-base mt-0.5">📏</span>
                      <div>
                        <span className="text-blue-400 font-semibold">Context Window</span>
                        <p className="text-gray-400 mt-0.5">How much text the model can "remember" at once. Bigger = better for long documents, codebases, or multi-turn chats. Scored on a log scale — going from 8K to 128K matters more than 128K to 1M.</p>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <span className="text-green-400 text-base mt-0.5">⚡</span>
                      <div>
                        <span className="text-green-400 font-semibold">Rate Limits</span>
                        <p className="text-gray-400 mt-0.5">How many requests you can make and how fast. Combines requests per minute (RPM), tokens per minute (TPM), and requests per day (RPD). Higher limits = more throughput for your apps.</p>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <span className="text-purple-400 text-base mt-0.5">🤖</span>
                      <div>
                        <span className="text-purple-400 font-semibold">Agentic Capabilities</span>
                        <p className="text-gray-400 mt-0.5">How well the model works as an "agent" — calling tools/APIs, returning structured JSON, reasoning through problems, handling images/audio. Important for building AI assistants and autonomous workflows.</p>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <span className="text-orange-400 text-base mt-0.5">💻</span>
                      <div>
                        <span className="text-orange-400 font-semibold">Coding Prowess</span>
                        <p className="text-gray-400 mt-0.5">How good the model is at writing, understanding, and debugging code. Based on code generation ability, tool use for IDEs, and reasoning capacity. Matters most if you're building dev tools or using AI for programming.</p>
                      </div>
                    </div>
                  </div>
                  <div className="pt-2 border-t border-dark-600 text-[10px] text-gray-500">
                    Final score = weighted average of all four. Adjust the sliders to prioritize what matters to you.
                  </div>
                </div>
              )}
            </div>
          </div>
          <div className="flex items-center gap-3">
            {useCustomWeights && (
              <>
                <span className={`text-xs font-medium ${Math.abs(weightTotal - 100) < 1 ? 'text-emerald-400' : 'text-amber-400'}`}>
                  Total: {weightTotal}%
                </span>
                <button
                  onClick={resetWeights}
                  className="text-xs text-gray-400 hover:text-white px-2 py-0.5 rounded bg-dark-600 hover:bg-dark-500 transition-colors"
                >
                  Reset
                </button>
              </>
            )}
            <label className="flex items-center gap-2 cursor-pointer">
              <span className="text-xs text-gray-400">Custom Weights</span>
              <div
                onClick={toggleCustomWeights}
                className={`w-10 h-5 rounded-full transition-colors relative ${useCustomWeights ? 'bg-blue-500' : 'bg-dark-600'}`}
              >
                <div className={`w-4 h-4 bg-white rounded-full absolute top-0.5 transition-transform ${useCustomWeights ? 'translate-x-5' : 'translate-x-0.5'}`} />
              </div>
            </label>
          </div>
        </div>

        {showAlgorithm && (
          <div className="mb-4 p-3 bg-dark-700/50 rounded-lg text-xs text-gray-400 space-y-2">
            <p><span className="text-blue-400 font-medium">Composite Score</span> = (Context × W₁) + (Rate × W₂) + (Agentic × W₃) + (Coding × W₄)</p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
              <div><span className="text-blue-400">Context:</span> log₂(tokens) / 20 × 100. 1M=100, 128K=85, 8K=65</div>
              <div><span className="text-green-400">Rate:</span> RPM(50pts) + TPM(30pts) + RPD(20pts). Higher=better</div>
              <div><span className="text-purple-400">Agentic:</span> Tools(50) + JSON(20) + Reasoning(15) + Multi(10) + Vision(5)</div>
              <div><span className="text-orange-400">Coding:</span> CodeGen(40) + Tools(25) + JSON(15) + Reasoning(15) + Context(5)</div>
            </div>
          </div>
        )}

        {useCustomWeights && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { key: 'context_window', label: 'Context Window', color: 'blue', icon: '📏' },
              { key: 'rate_limit', label: 'Rate Limits', color: 'green', icon: '⚡' },
              { key: 'agentic', label: 'Agentic', color: 'purple', icon: '🤖' },
              { key: 'coding', label: 'Coding', color: 'orange', icon: '💻' },
            ].map(({ key, label, color, icon }) => (
              <div key={key} className="bg-dark-700/50 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-medium text-gray-300">{icon} {label}</span>
                  <span className={`text-xs font-bold text-${color}-400`}>{weights[key]}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={weights[key]}
                  onChange={(e) => handleWeightChange(key, parseInt(e.target.value))}
                  className={`w-full h-1.5 bg-dark-600 rounded-full appearance-none cursor-pointer accent-${color}-500`}
                  style={{ accentColor: color === 'blue' ? '#3b82f6' : color === 'green' ? '#22c55e' : color === 'purple' ? '#a855f7' : '#f97316' }}
                />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Filters */}
      <div className="bg-dark-800/50 border border-dark-600 rounded-xl p-4 mb-6">
        <div className="flex flex-col lg:flex-row gap-4">
          {/* Search */}
          <div className="flex-1">
            <input
              type="text"
              placeholder="🔍 Search models..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full px-4 py-2 bg-dark-700 border border-dark-500 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500 transition-colors"
            />
          </div>
          
          {/* Provider filter */}
          <div className="flex flex-wrap gap-2 items-center">
            <FilterChip
              label="All"
              active={!filterProvider}
              onClick={() => setFilterProvider('')}
            />
            {providers.map(p => (
              <FilterChip
                key={p.name}
                label={`${p.name} (${p.model_count})`}
                active={filterProvider === p.name}
                onClick={() => setFilterProvider(filterProvider === p.name ? '' : p.name)}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Table */}
      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="bg-dark-800/50 border border-dark-600 rounded-xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="leaderboard-table w-full">
              <thead>
                <tr className="bg-dark-700/80">
                  <th className="px-4 py-3 text-center text-xs font-semibold text-gray-400 uppercase">#</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Model</th>
                  <SortHeader label="Score" field="score" currentSort={sortBy} currentOrder={sortOrder} onSort={handleSort} />
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Ctx Score</th>
                  <SortHeader label="Context" field="context_window" currentSort={sortBy} currentOrder={sortOrder} onSort={handleSort} />
                  <SortHeader label="RPM" field="rpm" currentSort={sortBy} currentOrder={sortOrder} onSort={handleSort} />
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Rate Score</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Agentic</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Coding</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Features</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-400 uppercase">Link</th>
                </tr>
              </thead>
              <tbody>
                {models.map((model, idx) => (
                  <ModelRow key={`${model.provider}-${model.model_id}`} model={model} rank={idx + 1} />
                ))}
              </tbody>
            </table>
          </div>
          
          {models.length === 0 && (
            <div className="text-center py-12 text-gray-500">
              <p className="text-lg">No models found</p>
              <p className="text-sm mt-1">Try adjusting your filters or trigger a scrape</p>
            </div>
          )}
          
          <div className="px-4 py-3 bg-dark-700/50 border-t border-dark-600 text-sm text-gray-400">
            Showing {models.length} models
            {stats?.last_scrape?.time && (
              <span className="ml-4">
                Last updated: {new Date(stats.last_scrape.time).toLocaleString()}
              </span>
            )}
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="mt-8 text-center text-gray-600 text-sm">
        <p>Free LLM Leaderboard • Built with FastAPI + React + TailwindCSS</p>
        <p className="mt-1">Data refreshes every 30 minutes • Only free models included</p>
      </footer>
    </div>
  );
}
