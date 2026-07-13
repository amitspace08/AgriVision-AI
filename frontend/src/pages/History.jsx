import React, { useState, useEffect } from 'react';
import api from '../services/api';
import Card from '../components/common/Card';
import Input from '../components/common/Input';
import Button from '../components/common/Button';
import { SkeletonList } from '../components/common/Loader';
import { FiSearch, FiTrash2, FiDownload, FiCheckCircle, FiAlertTriangle, FiEye } from 'react-icons/fi';

const History = () => {
  const [history, setHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  
  // Search & Filter state
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [skip, setSkip] = useState(0);
  const limit = 10;

  // Modal display for viewing report
  const [activeReport, setActiveReport] = useState(null);
  const [isReportLoading, setIsReportLoading] = useState(false);

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      let url = `/predict/history?skip=${skip}&limit=${limit}`;
      if (search) url += `&search=${search}`;
      if (statusFilter) url += `&status=${statusFilter}`;
      
      const res = await api.get(url);
      setHistory(res.data);
    } catch (err) {
      console.error("Error fetching history log:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [skip, search, statusFilter]);

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this scan from your history?")) return;
    
    try {
      await api.delete(`/predict/history/${id}`);
      // Remove from state locally
      setHistory(prev => prev.filter(item => item._id !== id));
    } catch (err) {
      console.error("Error deleting item:", err);
      alert(err.response?.data?.detail || "Could not delete record");
    }
  };

  const handleDownloadReport = async (id, crop, disease) => {
    try {
      const res = await api.get(`/predict/history/${id}/report`);
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(res.data, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute("href", dataStr);
      downloadAnchor.setAttribute("download", `agrivision_report_${crop.toLowerCase()}_${disease.toLowerCase().replace(" ", "_")}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
    } catch (err) {
      console.error("Error downloading report:", err);
      alert("Failed to download report");
    }
  };

  const handleViewReport = async (id) => {
    setIsReportLoading(true);
    try {
      const res = await api.get(`/predict/history/${id}/report`);
      setActiveReport(res.data);
    } catch (err) {
      console.error("Error fetching report details:", err);
      alert("Failed to load report summary");
    } finally {
      setIsReportLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-slate-100 tracking-wide border-l-4 border-brand-500 pl-3">
            Diagnostic Scan History
          </h2>
          <p className="text-xs text-slate-500 mt-1">Review, filter, and download reports for your past crop leaf scans</p>
        </div>
      </div>

      {/* Search and filter controls */}
      <Card className="p-4 flex flex-col md:flex-row gap-4 items-center justify-between">
        <Input
          placeholder="Search by crop (e.g. Tomato) or disease..."
          icon={FiSearch}
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setSkip(0); // Reset page
          }}
          className="max-w-md"
        />

        <div className="flex items-center gap-3 w-full md:w-auto">
          <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider shrink-0">Filter Status:</label>
          <select
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setSkip(0);
            }}
            className="px-3 py-2 rounded-xl text-xs glass-input text-slate-100 bg-slate-900 focus:outline-none w-full md:w-40"
          >
            <option value="">All Scans</option>
            <option value="Healthy">Healthy</option>
            <option value="Diseased">Diseased</option>
          </select>
        </div>
      </Card>

      {/* History content */}
      {isLoading ? (
        <SkeletonList count={4} />
      ) : history.length === 0 ? (
        <Card className="text-center p-12 text-slate-500">
          No matching prediction scans found. Upload a leaf image on the dashboard to run your first test.
        </Card>
      ) : (
        <div className="flex flex-col gap-4">
          <div className="grid grid-cols-1 gap-4">
            {history.map((item) => (
              <Card key={item._id} className="p-4 flex flex-col md:flex-row items-center justify-between gap-4 glass-card-hover">
                <div className="flex items-center gap-4 w-full md:w-auto">
                  {/* Image Thumbnail */}
                  <img
                    src={item.image_url.startsWith('http') ? item.image_url : `http://localhost:8000${item.image_url}`}
                    alt="Scan thumbnail"
                    className="w-16 h-16 rounded-xl object-cover border border-slate-800 shrink-0"
                  />
                  
                  <div>
                    <h3 className="text-sm font-bold text-slate-200">{item.crop_type} - {item.disease_name}</h3>
                    <div className="flex items-center gap-2 mt-1.5 text-xs text-slate-500">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        item.status === 'Healthy' 
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/10' 
                          : 'bg-rose-500/10 text-rose-400 border border-rose-500/10'
                      }`}>
                        {item.status}
                      </span>
                      <span>Confidence: <b>{(item.confidence * 100).toFixed(1)}%</b></span>
                      <span>•</span>
                      <span>{new Date(item.created_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 w-full md:w-auto justify-end border-t border-slate-800 md:border-none pt-3 md:pt-0">
                  <Button
                    size="sm"
                    variant="secondary"
                    icon={FiEye}
                    onClick={() => handleViewReport(item._id)}
                  >
                    Details
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    icon={FiDownload}
                    onClick={() => handleDownloadReport(item._id, item.crop_type, item.disease_name)}
                  >
                    Report
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    icon={FiTrash2}
                    onClick={() => handleDelete(item._id)}
                    className="!p-2.5"
                  />
                </div>
              </Card>
            ))}
          </div>

          {/* Simple Pagination */}
          <div className="flex justify-between items-center mt-2">
            <Button
              size="sm"
              variant="secondary"
              disabled={skip === 0}
              onClick={() => setSkip(prev => Math.max(0, prev - limit))}
            >
              Previous Page
            </Button>
            <span className="text-xs text-slate-500">
              Showing records {skip + 1} - {skip + history.length}
            </span>
            <Button
              size="sm"
              variant="secondary"
              disabled={history.length < limit}
              onClick={() => setSkip(prev => prev + limit)}
            >
              Next Page
            </Button>
          </div>
        </div>
      )}

      {/* View Detail Report Modal popup */}
      {activeReport && (
        <div className="fixed inset-0 bg-dark-950/80 backdrop-blur-md flex items-center justify-center z-50 p-4 animate-fade-in">
          <Card className="w-full max-w-2xl max-h-[85vh] overflow-y-auto flex flex-col gap-5 border border-slate-800 shadow-2xl relative">
            <div className="flex justify-between items-start border-b border-slate-800 pb-3">
              <div>
                <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Formal Diagnostic Report</span>
                <h3 className="text-lg font-bold text-slate-100 mt-1">{activeReport.crop} - {activeReport.diagnosis}</h3>
                <p className="text-[10px] text-slate-400 mt-1">Generated: {activeReport.generated_at}</p>
              </div>
              <button
                onClick={() => setActiveReport(null)}
                className="text-slate-500 hover:text-slate-300 text-xl font-bold"
              >
                &times;
              </button>
            </div>

            <div className="flex flex-col gap-4 text-sm text-slate-300">
              <div className="grid grid-cols-2 gap-4 border-b border-slate-900 pb-4">
                <div>
                  <span className="text-xs text-slate-500 block">Class Status</span>
                  <span className={`font-bold ${activeReport.status === 'Healthy' ? 'text-emerald-400' : 'text-rose-400'}`}>
                    {activeReport.status}
                  </span>
                </div>
                <div>
                  <span className="text-xs text-slate-500 block">Inference Confidence</span>
                  <span className="font-bold text-slate-200">{activeReport.confidence}</span>
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1">Scientific Description</h4>
                <p>{activeReport.diagnostic_details.description}</p>
              </div>

              {activeReport.status !== 'Healthy' && (
                <>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <h4 className="text-xs font-bold text-rose-400 uppercase tracking-widest mb-1">Observed Symptoms</h4>
                      <ul className="list-disc pl-4 flex flex-col gap-1 text-xs">
                        {activeReport.diagnostic_details.symptoms.map((s, idx) => <li key={idx}>{s}</li>)}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1 font-semibold">Primary Causes</h4>
                      <ul className="list-disc pl-4 flex flex-col gap-1 text-xs">
                        {activeReport.diagnostic_details.causes.map((c, idx) => <li key={idx}>{c}</li>)}
                      </ul>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col gap-3">
                    <div>
                      <h4 className="text-xs font-bold text-brand-400 uppercase tracking-widest mb-1">Organic Control</h4>
                      {activeReport.recommended_treatment.organic.map((t, idx) => (
                        <div key={idx} className="text-xs mt-1">
                          <b>{t.name}</b>: {t.instructions}
                        </div>
                      ))}
                    </div>
                    <div className="border-t border-slate-800 pt-3">
                      <h4 className="text-xs font-bold text-slate-300 uppercase tracking-widest mb-1">Chemical Control</h4>
                      {activeReport.recommended_treatment.chemical.map((t, idx) => (
                        <div key={idx} className="text-xs mt-1">
                          <b>{t.name}</b>: {t.instructions}
                        </div>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1">Preventive Measures</h4>
                    <ul className="list-disc pl-4 flex flex-col gap-1 text-xs">
                      {activeReport.recommended_treatment.preventive_actions.map((p, idx) => <li key={idx}>{p}</li>)}
                    </ul>
                  </div>
                </>
              )}
            </div>

            <div className="flex justify-end gap-3 mt-2 border-t border-slate-800 pt-3">
              <Button size="sm" variant="secondary" onClick={() => setActiveReport(null)}>
                Close Report
              </Button>
              <Button
                size="sm"
                variant="primary"
                icon={FiDownload}
                onClick={() => handleDownloadReport(activeReport.prediction_id, activeReport.crop, activeReport.diagnosis)}
              >
                Download JSON Report
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
};

export default History;
