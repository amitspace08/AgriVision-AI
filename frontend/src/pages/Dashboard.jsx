import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import { SkeletonCard } from '../components/common/Loader';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { FiUploadCloud, FiCpu, FiTrendingUp, FiCheckCircle, FiAlertTriangle, FiPlus, FiArrowRight } from 'react-icons/fi';

const Dashboard = () => {
  const { user } = useAuth();

  // ML Scan states
  const [scanFile, setScanFile] = useState(null);
  const [scanPreview, setScanPreview] = useState(null);
  const [isScanning, setIsScanning] = useState(false);
  const [scanResult, setScanResult] = useState(null);
  const [scanError, setScanError] = useState('');

  // Market selector states
  const [states, setStates] = useState([]);
  const [districts, setDistricts] = useState([]);
  const [markets, setMarkets] = useState([]);
  const [commodities, setCommodities] = useState([]);
  
  const [selectedState, setSelectedState] = useState('');
  const [selectedDistrict, setSelectedDistrict] = useState('');
  const [selectedMarket, setSelectedMarket] = useState('');
  const [selectedCommodity, setSelectedCommodity] = useState('');
  const [timeRange, setTimeRange] = useState(30); // 7, 30, 90 days

  // Market trends states
  const [priceTrend, setPriceTrend] = useState([]);
  const [priceRec, setPriceRec] = useState(null);
  const [isMarketLoading, setIsMarketLoading] = useState(false);
  const [marketError, setMarketError] = useState('');

  // Dashboard overall stat cards
  const [totalScans, setTotalScans] = useState(0);
  const [healthyScans, setHealthyScans] = useState(0);

  const fileInputRef = useRef(null);

  // 1. Initial Load: Locations list & Profile defaults
  useEffect(() => {
    const fetchInitialDropdowns = async () => {
      try {
        const [statesRes, commoditiesRes, historyRes] = await Promise.all([
          api.get('/market/states'),
          api.get('/market/commodities'),
          api.get('/predict/history?limit=100')
        ]);
        
        setStates(statesRes.data);
        setCommodities(commoditiesRes.data);
        
        // Calculate basic stats
        const history = historyRes.data;
        setTotalScans(history.length);
        setHealthyScans(history.filter(item => item.status === 'Healthy').length);

        // Apply defaults from user profile
        if (user) {
          const uLoc = user.location || {};
          setSelectedState(uLoc.state || statesRes.data[0] || '');
          setSelectedDistrict(uLoc.district || '');
          setSelectedMarket(uLoc.market || '');
          setSelectedCommodity(user.preferred_crop || commoditiesRes.data[0] || '');
        }
      } catch (err) {
        console.error("Error loading dropdown data:", err);
      }
    };
    fetchInitialDropdowns();
  }, [user]);

  // 2. Cascade Dropdowns: State changed -> fetch districts
  useEffect(() => {
    const fetchDistricts = async () => {
      if (!selectedState) return;
      try {
        const res = await api.get(`/market/districts?state=${selectedState}`);
        setDistricts(res.data);
        // Reset/auto-select district if not set or invalid
        if (user && user.location && user.location.state === selectedState && res.data.includes(user.location.district)) {
          setSelectedDistrict(user.location.district);
        } else {
          setSelectedDistrict(res.data[0] || '');
        }
      } catch (err) {
        console.error("Error fetching districts:", err);
      }
    };
    fetchDistricts();
  }, [selectedState]);

  // 3. Cascade Dropdowns: District changed -> fetch markets
  useEffect(() => {
    const fetchMarkets = async () => {
      if (!selectedState || !selectedDistrict) return;
      try {
        const res = await api.get(`/market/markets?state=${selectedState}&district=${selectedDistrict}`);
        setMarkets(res.data);
        if (user && user.location && user.location.district === selectedDistrict && res.data.includes(user.location.market)) {
          setSelectedMarket(user.location.market);
        } else {
          setSelectedMarket(res.data[0] || '');
        }
      } catch (err) {
        console.error("Error fetching markets:", err);
      }
    };
    fetchMarkets();
  }, [selectedState, selectedDistrict]);

  // 4. Fetch Market Trends & Recommendation
  const fetchMarketIntelligence = async () => {
    if (!selectedState || !selectedDistrict || !selectedMarket || !selectedCommodity) return;
    
    setIsMarketLoading(true);
    setMarketError('');
    try {
      const [trendRes, recRes] = await Promise.all([
        api.get(`/market/trends?state=${selectedState}&district=${selectedDistrict}&market=${selectedMarket}&commodity=${selectedCommodity}&days=${timeRange}`),
        api.get(`/market/recommend?state=${selectedState}&district=${selectedDistrict}&market=${selectedMarket}&commodity=${selectedCommodity}`)
      ]);
      setPriceTrend(trendRes.data);
      setPriceRec(recRes.data);
    } catch (err) {
      console.error("Error loading price trends:", err);
      setMarketError(err.response?.data?.detail || 'Failed to retrieve market records.');
    } finally {
      setIsMarketLoading(false);
    }
  };

  useEffect(() => {
    fetchMarketIntelligence();
  }, [selectedState, selectedDistrict, selectedMarket, selectedCommodity, timeRange]);

  // 5. Image Drop & Upload Handlers
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setScanFile(file);
      setScanPreview(URL.createObjectURL(file));
      setScanResult(null);
      setScanError('');
    }
  };

  const handleDragOver = (e) => e.preventDefault();

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
      setScanFile(file);
      setScanPreview(URL.createObjectURL(file));
      setScanResult(null);
      setScanError('');
    }
  };

  const executeScan = async () => {
    if (!scanFile) return;
    
    setIsScanning(true);
    setScanError('');
    setScanResult(null);

    const formData = new FormData();
    formData.append('file', scanFile);

    try {
      const res = await api.post('/predict/scan', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setScanResult(res.data);
      // Increment stats locally
      setTotalScans(prev => prev + 1);
      if (res.data.status === 'Healthy') {
        setHealthyScans(prev => prev + 1);
      }
    } catch (err) {
      console.error("Error running diagnosis:", err);
      setScanError(err.response?.data?.detail || 'Error processing leaf analysis. Please try again.');
    } finally {
      setIsScanning(false);
    }
  };

  return (
    <div className="flex flex-col gap-8 animate-fade-in">
      
      {/* 1. Metric Overview Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card className="flex items-center justify-between p-6">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-widest">Total Scans Run</span>
            <h2 className="text-3xl font-bold text-slate-100 mt-2 glow-text-green">{totalScans}</h2>
            <p className="text-xs text-slate-500 mt-1">Diagnostic scan counts</p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-brand-500/10 border border-brand-500/20 flex items-center justify-center">
            <FiCpu className="text-xl text-brand-400" />
          </div>
        </Card>

        <Card className="flex items-center justify-between p-6">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-widest">Crop Health Index</span>
            <h2 className="text-3xl font-bold text-slate-100 mt-2">
              {totalScans > 0 ? `${Math.round((healthyScans / totalScans) * 100)}%` : '0%'}
            </h2>
            <p className="text-xs text-emerald-400 font-medium mt-1">{healthyScans} healthy leaves</p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center">
            <FiCheckCircle className="text-xl text-emerald-400" />
          </div>
        </Card>

        <Card className="flex items-center justify-between p-6">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-widest">Today's Modal Price</span>
            <h2 className="text-3xl font-bold text-slate-100 mt-2">
              {priceRec ? `₹${priceRec.current_price}` : '₹0'}
            </h2>
            <p className="text-xs text-slate-500 mt-1">Per quintal rate in local mandi</p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center">
            <FiTrendingUp className="text-xl text-indigo-400" />
          </div>
        </Card>

        <Card className="flex items-center justify-between p-6">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-widest">AI Market Advice</span>
            <div className="mt-2 flex items-center gap-2">
              {priceRec ? (
                <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                  priceRec.recommendation.includes('SELL') 
                    ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30' 
                    : 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                }`}>
                  {priceRec.recommendation}
                </span>
              ) : (
                <span className="text-slate-500 text-sm">No data</span>
              )}
            </div>
            <p className="text-[10px] text-slate-400 mt-2 truncate max-w-[180px]" title={priceRec?.explanation}>
              {priceRec ? priceRec.explanation : 'Setup location filters below'}
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-slate-800 border border-slate-700 flex items-center justify-center">
            <FiArrowRight className="text-xl text-slate-400" />
          </div>
        </Card>
      </section>

      {/* 2. Main Columns: Scanning panel and Market panel */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* Left Column: Crop Scanner */}
        <section className="flex flex-col gap-6">
          <h2 className="text-lg font-bold text-slate-100 tracking-wide border-l-4 border-brand-500 pl-3">
            AI Crop Health Diagnosis
          </h2>

          <Card className="flex flex-col items-center">
            {/* Image Preview / Drag Area */}
            <div
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              className={`
                w-full h-64 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center relative overflow-hidden transition-all duration-300
                ${scanPreview ? 'border-slate-800 bg-slate-900/30' : 'border-slate-800 hover:border-brand-500/40 bg-slate-900/10 hover:bg-slate-900/20 cursor-pointer'}
              `}
              onClick={() => !scanPreview && fileInputRef.current.click()}
            >
              <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileChange}
                accept="image/*"
                className="hidden"
              />

              {scanPreview ? (
                <>
                  <img src={scanPreview} alt="Crop Leaf Preview" className="w-full h-full object-cover" />
                  
                  {/* CSS Leaf Laser Scan Effect */}
                  {isScanning && (
                    <div className="absolute top-0 left-0 right-0 h-1.5 scanner-laser animate-scan" />
                  )}
                </>
              ) : (
                <div className="flex flex-col items-center gap-3 p-6 text-center">
                  <div className="w-14 h-14 rounded-2xl bg-brand-600/10 flex items-center justify-center text-brand-400 border border-brand-500/10">
                    <FiUploadCloud className="text-2xl" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-slate-300">Drag & Drop leaf photo</p>
                    <p className="text-xs text-slate-500 mt-1">Supports JPG, JPEG, PNG (max 5MB)</p>
                  </div>
                  <Button size="sm" variant="outline" className="mt-2">
                    Browse Files
                  </Button>
                </div>
              )}
            </div>

            {/* Diagnostics Controls */}
            {scanPreview && (
              <div className="w-full flex gap-3 mt-4">
                <Button
                  variant="secondary"
                  className="flex-1"
                  disabled={isScanning}
                  onClick={() => {
                    setScanFile(null);
                    setScanPreview(null);
                    setScanResult(null);
                    setScanError('');
                  }}
                >
                  Clear Image
                </Button>
                <Button
                  variant="primary"
                  className="flex-1 shadow-lg shadow-brand-600/20"
                  isLoading={isScanning}
                  onClick={executeScan}
                >
                  Scan Crop Leaf
                </Button>
              </div>
            )}

            {scanError && (
              <div className="w-full p-4 mt-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs font-semibold">
                {scanError}
              </div>
            )}
          </Card>

          {/* Diagnostic Result Details */}
          {scanResult && (
            <Card className="border-l-4 border-l-brand-500 animate-slide-up">
              <div className="flex justify-between items-start gap-4 pb-4 border-b border-slate-800">
                <div>
                  <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Leaf Diagnosis</span>
                  <h3 className="text-xl font-bold text-slate-100 mt-1">{scanResult.crop_type} - {scanResult.disease_name}</h3>
                  <div className="flex items-center gap-2 mt-2">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      scanResult.status === 'Healthy' 
                        ? 'bg-emerald-500/15 text-emerald-400' 
                        : 'bg-rose-500/15 text-rose-400'
                    }`}>
                      {scanResult.status}
                    </span>
                    <span className="text-xs text-slate-400">
                      Confidence: <b>{(scanResult.confidence * 100).toFixed(1)}%</b>
                    </span>
                  </div>
                </div>
                <div className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
                  scanResult.metadata.severity === 'High' 
                    ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' 
                    : scanResult.metadata.severity === 'Medium' 
                      ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20' 
                      : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                }`}>
                  Severity: {scanResult.metadata.severity}
                </div>
              </div>

              {/* Detail Blocks */}
              <div className="mt-4 flex flex-col gap-4 text-sm text-slate-300">
                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1.5">Description</h4>
                  <p>{scanResult.metadata.scientific_description}</p>
                </div>

                {scanResult.status !== 'Healthy' && (
                  <>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <h4 className="text-xs font-bold text-rose-400 uppercase tracking-widest mb-1.5 flex items-center gap-1.5">
                          <FiAlertTriangle /> Symptoms
                        </h4>
                        <ul className="list-disc pl-4 flex flex-col gap-1 text-slate-300">
                          {scanResult.metadata.symptoms.map((s, idx) => <li key={idx}>{s}</li>)}
                        </ul>
                      </div>
                      <div>
                        <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1.5">Causes</h4>
                        <ul className="list-disc pl-4 flex flex-col gap-1 text-slate-300">
                          {scanResult.metadata.causes.map((c, idx) => <li key={idx}>{c}</li>)}
                        </ul>
                      </div>
                    </div>

                    <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 mt-2 flex flex-col gap-3">
                      <div>
                        <h4 className="text-xs font-bold text-brand-400 uppercase tracking-widest mb-1">Organic Management</h4>
                        {scanResult.metadata.organic_treatment.length > 0 ? (
                          scanResult.metadata.organic_treatment.map((t, idx) => (
                            <div key={idx} className="mt-1">
                              <span className="font-semibold text-slate-200">{t.name}:</span> {t.instructions}
                            </div>
                          ))
                        ) : <span className="text-slate-500 text-xs">No organic recommendation listed.</span>}
                      </div>

                      <div className="border-t border-slate-800 pt-3">
                        <h4 className="text-xs font-bold text-slate-300 uppercase tracking-widest mb-1">Chemical Options</h4>
                        {scanResult.metadata.chemical_treatment.length > 0 ? (
                          scanResult.metadata.chemical_treatment.map((t, idx) => (
                            <div key={idx} className="mt-1">
                              <span className="font-semibold text-slate-200">{t.name}:</span> {t.instructions}
                            </div>
                          ))
                        ) : <span className="text-slate-500 text-xs">No chemical fungicides recommended.</span>}
                      </div>
                    </div>
                  </>
                )}
                
                <div className="flex justify-between items-center text-xs text-slate-500 border-t border-slate-800 pt-3 mt-2">
                  <span>Recovery time: <b>{scanResult.metadata.expected_recovery_time}</b></span>
                  {scanResult.metadata.safety_instructions.length > 0 && (
                    <span className="text-amber-500/80 truncate max-w-[200px]" title={scanResult.metadata.safety_instructions[0]}>
                      ⚠️ Safety: {scanResult.metadata.safety_instructions[0]}
                    </span>
                  )}
                </div>
              </div>
            </Card>
          )}
        </section>

        {/* Right Column: Market Intelligence */}
        <section className="flex flex-col gap-6">
          <h2 className="text-lg font-bold text-slate-100 tracking-wide border-l-4 border-indigo-500 pl-3">
            Mandi Price & Market Intelligence
          </h2>

          {/* Filtering selectors */}
          <Card className="flex flex-col gap-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">State</label>
                <select
                  value={selectedState}
                  onChange={(e) => setSelectedState(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl text-xs glass-input text-slate-100 bg-slate-900/60 focus:outline-none"
                >
                  {states.map(s => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">District</label>
                <select
                  value={selectedDistrict}
                  onChange={(e) => setSelectedDistrict(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl text-xs glass-input text-slate-100 bg-slate-900/60 focus:outline-none"
                  disabled={districts.length === 0}
                >
                  {districts.map(d => <option key={d} value={d}>{d}</option>)}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">APMC Mandi</label>
                <select
                  value={selectedMarket}
                  onChange={(e) => setSelectedMarket(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl text-xs glass-input text-slate-100 bg-slate-900/60 focus:outline-none"
                  disabled={markets.length === 0}
                >
                  {markets.map(m => <option key={m} value={m}>{m}</option>)}
                </select>
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Commodity Crop</label>
                <select
                  value={selectedCommodity}
                  onChange={(e) => setSelectedCommodity(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl text-xs glass-input text-slate-100 bg-slate-900/60 focus:outline-none"
                >
                  {commodities.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
            </div>

            {/* Time selector and Loader */}
            <div className="flex justify-between items-center border-t border-slate-800 pt-3">
              <span className="text-xs text-slate-500 font-medium">Trends Timeline:</span>
              <div className="flex gap-2">
                {[7, 30, 90].map(days => (
                  <button
                    key={days}
                    onClick={() => setTimeRange(days)}
                    className={`px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                      timeRange === days
                        ? 'bg-indigo-600 text-white'
                        : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {days} Days
                  </button>
                ))}
              </div>
            </div>
          </Card>

          {/* Market Intelligence Loading skeleton */}
          {isMarketLoading ? (
            <SkeletonCard className="h-64" />
          ) : marketError ? (
            <Card className="p-6 text-center text-rose-400 text-sm border border-rose-500/10 bg-rose-500/5">
              {marketError}
            </Card>
          ) : (
            <>
              {/* Trends chart */}
              <Card className="p-4 flex flex-col gap-4">
                <div className="flex justify-between items-center px-2">
                  <div>
                    <h3 className="text-sm font-bold text-slate-200">{selectedCommodity} Mandi Rates</h3>
                    <p className="text-[10px] text-slate-500 mt-0.5">{selectedMarket}, {selectedState}</p>
                  </div>
                  <span className="text-xs font-semibold text-slate-400">Modal price (₹/Quintal)</span>
                </div>

                <div className="w-full h-56">
                  {priceTrend.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={priceTrend} margin={{ top: 10, right: 5, left: -20, bottom: 0 }}>
                        <defs>
                          <linearGradient id="colorModal" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                            <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.03)" />
                        <XAxis dataKey="date" stroke="rgba(255,255,255,0.3)" fontSize={9} />
                        <YAxis stroke="rgba(255,255,255,0.3)" fontSize={9} />
                        <Tooltip
                          contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '8px' }}
                          labelStyle={{ color: '#94a3b8', fontSize: 10, fontWeight: 'bold' }}
                          itemStyle={{ color: '#f1f5f9', fontSize: 11 }}
                        />
                        <Area type="monotone" dataKey="modal_price" name="Rate" stroke="#6366f1" fillOpacity={1} fill="url(#colorModal)" strokeWidth={2} />
                      </AreaChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-xs text-slate-500">
                      No price trend records found.
                    </div>
                  )}
                </div>
              </Card>

              {/* AI Recommendation Explanation Card */}
              {priceRec && (
                <Card className={`border-l-4 p-5 animate-slide-up ${
                  priceRec.recommendation.includes('SELL') 
                    ? 'border-l-emerald-500 bg-emerald-500/5' 
                    : 'border-l-amber-500 bg-amber-500/5'
                }`}>
                  <div className="flex justify-between items-center pb-3 border-b border-slate-800">
                    <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">AI Market Decision</span>
                    <h3 className={`text-base font-extrabold ${
                      priceRec.recommendation.includes('SELL') ? 'text-emerald-400' : 'text-amber-400'
                    }`}>
                      {priceRec.recommendation}
                    </h3>
                  </div>
                  <div className="mt-3 text-slate-300 text-sm flex flex-col gap-3">
                    <p className="leading-relaxed">{priceRec.explanation}</p>
                    
                    <div className="grid grid-cols-3 gap-2 mt-2 pt-3 border-t border-slate-800/80 text-xs">
                      <div>
                        <span className="text-slate-500 block">30D Avg Rate</span>
                        <span className="font-bold text-slate-300">₹{priceRec.average_30day}</span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Price Variance</span>
                        <span className={`font-bold ${priceRec.price_difference_pct >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                          {priceRec.price_difference_pct >= 0 ? '+' : ''}{priceRec.price_difference_pct}%
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Market Trend</span>
                        <span className="font-bold text-indigo-400 uppercase">{priceRec.trend}</span>
                      </div>
                    </div>
                  </div>
                </Card>
              )}
            </>
          )}
        </section>

      </div>
    </div>
  );
};

export default Dashboard;
