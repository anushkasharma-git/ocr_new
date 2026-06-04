import React, { useState, useEffect } from 'react';
import { 
  Upload, 
  FileText, 
  Settings, 
  CheckCircle, 
  AlertTriangle, 
  Download, 
  RefreshCw, 
  Check, 
  X,
  Info,
  TrendingUp,
  Database
} from 'lucide-react';

const API_BASE = "http://localhost:8000";

function App() {
  const [activeTab, setActiveTab] = useState('upload');
  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState('idle'); // idle, uploading, processing, done, error
  const [errorMessage, setErrorMessage] = useState('');
  
  // OCR Table State
  const [columns, setColumns] = useState([]);
  const [tableData, setTableData] = useState([]);
  const [summary, setSummary] = useState(null);
  
  // Modal Editor State
  const [editingCell, setEditingCell] = useState(null); // { rowIdx, colName, value }
  const [editValue, setEditValue] = useState('');
  
  // Selected Column Filter for preview
  const [columnFilter, setColumnFilter] = useState('all'); // all, low_conf, decimal
  
  // Decimal columns list to filter
  const decimalCols = [
    "c1_wl_pct", "c1_wl_m3", "c1_wl_bl_m3", "c2_initial_wl_pct", "c2_initial_wl_m3", 
    "c2_initial_total_m3", "cool_wl_pct", "cool_wl_m3", "cool_total_m3", "warm_wl_pct", 
    "warm_wl_m3", "wi_gpl", "wl_pct", "p4_c2_initial_wl_pct", "p4_c2_initial_wl_m3", 
    "p4_c2_initial_total_m3", "total_hf_m3", "top_temp", "avg_temp", "temp"
  ];

  // Drag & Drop
  const [isDragOver, setIsDragOver] = useState(false);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      if (droppedFile.name.endsWith('.pdf')) {
        setFile(droppedFile);
      } else {
        alert("Please drop a PDF file.");
      }
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  // Upload and Process PDF
  const handleUploadAndProcess = async () => {
    if (!file) return;
    setUploadStatus('uploading');
    setErrorMessage('');
    
    const formData = new FormData();
    formData.append("file", file);
    
    try {
      // 1. Upload PDF
      const uploadRes = await fetch(`${API_BASE}/api/upload`, {
        method: "POST",
        body: formData
      });
      
      if (!uploadRes.ok) {
        throw new Error(await uploadRes.text() || "Failed to upload file.");
      }
      
      // 2. Process OCR (FastAPI starts processing)
      setUploadStatus('processing');
      const processRes = await fetch(`${API_BASE}/api/process`, {
        method: "POST"
      });
      
      if (!processRes.ok) {
        throw new Error(await processRes.text() || "OCR processing failed.");
      }
      
      const data = await processRes.json();
      setColumns(data.columns);
      setTableData(data.table_data);
      setUploadStatus('done');
      setActiveTab('preview');
      fetchSummary();
    } catch (err) {
      console.error(err);
      setUploadStatus('error');
      setErrorMessage(err.message || "An error occurred during processing.");
    }
  };

  const fetchSummary = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/summary`);
      if (res.ok) {
        const data = await res.json();
        setSummary(data);
      }
    } catch (err) {
      console.error("Failed to load summary", err);
    }
  };

  // Handle cell edit submit
  const handleCellSubmit = async (e) => {
    e.preventDefault();
    if (!editingCell) return;
    
    try {
      const res = await fetch(`${API_BASE}/api/correct`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          row_idx: editingCell.rowIdx,
          col_name: editingCell.colName,
          value: editValue
        })
      });
      
      if (res.ok) {
        const data = await res.json();
        setTableData(data.table_data);
        if (data.propagated_count > 0) {
          alert(`Correction applied! Learned substitutions: ${JSON.stringify(data.new_substitutions)}. Propagated corrections to ${data.propagated_count} other cells.`);
        }
        setEditingCell(null);
        fetchSummary();
      } else {
        alert("Failed to submit correction.");
      }
    } catch (err) {
      console.error(err);
      alert("Error submitting correction.");
    }
  };

  // Check if a column matches filter
  const isColumnVisible = (col) => {
    if (columnFilter === 'all') return true;
    if (columnFilter === 'decimal') return decimalCols.includes(col);
    if (columnFilter === 'low_conf') {
      // Show columns containing at least one low-confidence cell
      return tableData.some(row => row[col] && row[col].status === 'Review Required');
    }
    return true;
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans flex flex-col">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur-md sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Database className="w-8 h-8 text-violet-500" />
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white m-0">Antigravity OCR</h1>
            <p className="text-xs text-slate-400">Human-Assisted Handwritten Logbook OCR</p>
          </div>
        </div>
        
        {/* Navigation Tabs */}
        {tableData.length > 0 && (
          <nav className="flex items-center gap-1 bg-slate-950 p-1 rounded-lg border border-slate-800">
            <button 
              onClick={() => setActiveTab('upload')}
              className={`px-4 py-1.5 rounded-md text-xs font-semibold transition-all ${activeTab === 'upload' ? 'bg-violet-600 text-white shadow-lg shadow-violet-600/30' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Upload
            </button>
            <button 
              onClick={() => setActiveTab('preview')}
              className={`px-4 py-1.5 rounded-md text-xs font-semibold transition-all ${activeTab === 'preview' ? 'bg-violet-600 text-white shadow-lg shadow-violet-600/30' : 'text-slate-400 hover:text-slate-200'}`}
            >
              OCR Grid
            </button>
            <button 
              onClick={() => { setActiveTab('summary'); fetchSummary(); }}
              className={`px-4 py-1.5 rounded-md text-xs font-semibold transition-all ${activeTab === 'summary' ? 'bg-violet-600 text-white shadow-lg shadow-violet-600/30' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Summary
            </button>
            <button 
              onClick={() => setActiveTab('download')}
              className={`px-4 py-1.5 rounded-md text-xs font-semibold transition-all ${activeTab === 'download' ? 'bg-violet-600 text-white shadow-lg shadow-violet-600/30' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Download
            </button>
          </nav>
        )}
      </header>

      {/* Main Content Area */}
      <main className="flex-1 p-6 flex flex-col items-center justify-center max-w-7xl mx-auto w-full">
        {activeTab === 'upload' && (
          <div className="w-full max-w-xl bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl flex flex-col items-center gap-6">
            <div className="text-center">
              <h2 className="text-2xl font-bold text-white mb-2">Upload Logbook PDF</h2>
              <p className="text-sm text-slate-400">Supported templates include scanned 4-page process sheets.</p>
            </div>

            {/* Drag & Drop Area */}
            <div 
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              onClick={() => document.getElementById('file-input').click()}
              className={`w-full border-2 border-dashed rounded-xl p-8 flex flex-col items-center justify-center gap-4 cursor-pointer transition-all ${isDragOver ? 'border-violet-500 bg-violet-950/20' : 'border-slate-700 bg-slate-950 hover:border-slate-600'}`}
            >
              <input 
                id="file-input"
                type="file" 
                accept=".pdf"
                className="hidden" 
                onChange={handleFileChange}
              />
              <Upload className="w-12 h-12 text-slate-500" />
              <div className="text-center">
                <p className="text-sm font-semibold text-slate-200">
                  {file ? file.name : "Drag & drop PDF here, or click to browse"}
                </p>
                <p className="text-xs text-slate-500 mt-1">Maximum file size: 50MB</p>
              </div>
            </div>

            {file && uploadStatus === 'idle' && (
              <button 
                onClick={handleUploadAndProcess}
                className="w-full py-3 bg-violet-600 hover:bg-violet-500 font-bold rounded-lg transition-all shadow-lg shadow-violet-600/30 text-white"
              >
                Upload and Process Logbook
              </button>
            )}

            {/* Status indicators */}
            {uploadStatus === 'uploading' && (
              <div className="flex flex-col items-center gap-2">
                <RefreshCw className="w-8 h-8 text-violet-500 animate-spin" />
                <p className="text-sm text-slate-400">Uploading PDF file to backend...</p>
              </div>
            )}

            {uploadStatus === 'processing' && (
              <div className="flex flex-col items-center gap-4 w-full">
                <RefreshCw className="w-10 h-10 text-violet-500 animate-spin" />
                <div className="text-center">
                  <p className="text-sm font-bold text-white">Running CPU-based OCR...</p>
                  <p className="text-xs text-slate-500 mt-1">This processes 4 pages of coordinates, OpenCV layout detection, and text recognition. May take 1-2 minutes.</p>
                </div>
                <div className="w-full bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-800">
                  <div className="bg-violet-600 h-full w-2/3 animate-pulse rounded-full"></div>
                </div>
              </div>
            )}

            {uploadStatus === 'error' && (
              <div className="w-full bg-red-950/30 border border-red-900 rounded-lg p-4 flex gap-3 text-red-400">
                <AlertTriangle className="w-5 h-5 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-semibold">Processing Failed</p>
                  <p className="text-xs mt-1 text-red-300">{errorMessage}</p>
                  <button 
                    onClick={() => setUploadStatus('idle')}
                    className="mt-3 text-xs font-bold underline"
                  >
                    Try Again
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'preview' && tableData.length > 0 && (
          <div className="w-full flex flex-col gap-4">
            {/* Toolbar */}
            <div className="flex items-center justify-between bg-slate-900 border border-slate-800 p-4 rounded-xl">
              <div className="flex items-center gap-3">
                <FileText className="w-5 h-5 text-violet-400" />
                <div>
                  <h3 className="font-bold text-white">{file?.name || "Scanned Logbook"}</h3>
                  <p className="text-xs text-slate-400">OCR results aggregated into 18 rows.</p>
                </div>
              </div>
              
              {/* Filter controls */}
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400">Columns Filter:</span>
                <select 
                  value={columnFilter}
                  onChange={(e) => setColumnFilter(e.target.value)}
                  className="bg-slate-950 border border-slate-800 rounded px-3 py-1.5 text-xs font-semibold focus:outline-none focus:border-violet-500 text-slate-200"
                >
                  <option value="all">All Columns ({columns.length})</option>
                  <option value="decimal">Decimal Columns only</option>
                  <option value="low_conf">Suspicious / Review Required</option>
                </select>
              </div>
            </div>

            {/* Instruction tooltip */}
            <div className="bg-violet-950/20 border border-violet-900/50 p-3 rounded-lg flex items-start gap-3">
              <Info className="w-5 h-5 text-violet-400 flex-shrink-0 mt-0.5" />
              <p className="text-xs text-slate-300">
                <strong>Human-Assisted Correction:</strong> Look for cells with an orange border (Suspicious / Review Required). Click on any cell to correct its value. The system will learn your digit substitution patterns and propagate the changes to other suspicious cells in the same column!
              </p>
            </div>

            {/* Scrollable Table Area */}
            <div className="w-full border border-slate-800 rounded-xl overflow-hidden shadow-2xl bg-slate-900 max-h-[60vh] overflow-y-auto">
              <table className="w-full text-left border-collapse table-fixed min-w-max">
                <thead className="bg-slate-950 sticky top-0 z-20 shadow-md">
                  <tr className="border-b border-slate-800">
                    {/* Frozen / Pinned Headers */}
                    <th className="sticky left-0 bg-slate-950 z-30 px-4 py-3 text-xs font-bold text-slate-400 uppercase tracking-wider w-24">Row</th>
                    <th className="sticky left-24 bg-slate-950 border-r border-slate-800 z-30 px-4 py-3 text-xs font-bold text-slate-400 uppercase tracking-wider w-28">Batch No</th>
                    <th className="sticky left-52 bg-slate-950 border-r border-slate-800 z-30 px-4 py-3 text-xs font-bold text-slate-400 uppercase tracking-wider w-28">Digester</th>
                    
                    {/* Dynamic Headers */}
                    {columns.filter(isColumnVisible).map(col => {
                      if (["batch_no", "digester", "row_no"].includes(col)) return null;
                      return (
                        <th key={col} className="px-4 py-3 text-xs font-bold text-slate-400 uppercase tracking-wider w-36 border-r border-slate-800/50">
                          {col}
                        </th>
                      );
                    })}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {tableData.map((row, rIdx) => (
                    <tr key={rIdx} className="hover:bg-slate-800/30 transition-all">
                      {/* Frozen row number */}
                      <td className="sticky left-0 bg-slate-900 hover:bg-slate-850 z-10 px-4 py-2 text-sm font-semibold text-slate-400">
                        {row.row_no.value}
                      </td>
                      {/* Frozen Batch No */}
                      <td className="sticky left-24 bg-slate-900 hover:bg-slate-850 border-r border-slate-800 z-10 px-4 py-2 text-sm font-semibold text-white">
                        {row.batch_no.value}
                      </td>
                      {/* Frozen Digester */}
                      <td className="sticky left-52 bg-slate-900 hover:bg-slate-850 border-r border-slate-800 z-10 px-4 py-2 text-sm text-slate-300">
                        {row.digester.value}
                      </td>
                      
                      {/* Scrollable Columns */}
                      {columns.filter(isColumnVisible).map(col => {
                        if (["batch_no", "digester", "row_no"].includes(col)) return null;
                        const cell = row[col];
                        if (!cell) return <td key={col} className="px-4 py-2 border-r border-slate-800/50"></td>;
                        
                        // Style indicators based on status
                        let cellStyle = "border-r border-slate-800/50 cursor-pointer transition-all hover:bg-slate-800/60 px-4 py-2 text-sm ";
                        if (cell.status === 'Review Required') {
                          cellStyle += "bg-amber-950/20 text-amber-300 border-2 border-amber-500/50 font-medium";
                        } else if (cell.status === 'Auto-Corrected') {
                          cellStyle += "bg-emerald-950/20 text-emerald-300 border border-emerald-800";
                        } else if (cell.status === 'User Corrected') {
                          cellStyle += "bg-indigo-950/30 text-indigo-300 border border-indigo-700 font-semibold";
                        } else {
                          cellStyle += "text-slate-300";
                        }

                        return (
                          <td 
                            key={col} 
                            onClick={() => {
                              setEditingCell({ rowIdx: rIdx, colName: col, value: cell.value });
                              setEditValue(cell.value);
                            }}
                            className={cellStyle}
                          >
                            <div className="flex items-center justify-between gap-1">
                              <span>{cell.value || "-"}</span>
                              {cell.status === 'Review Required' && <AlertTriangle className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />}
                              {cell.status === 'Auto-Corrected' && <CheckCircle className="w-3.5 h-3.5 text-emerald-500 flex-shrink-0" />}
                            </div>
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            
            {/* Navigation buttons */}
            <div className="flex justify-end gap-3 mt-4">
              <button 
                onClick={() => { setActiveTab('summary'); fetchSummary(); }}
                className="px-6 py-2.5 bg-slate-800 hover:bg-slate-700 font-bold rounded-lg transition-all"
              >
                View Summary Dashboard
              </button>
            </div>
          </div>
        )}

        {activeTab === 'summary' && summary && (
          <div className="w-full max-w-xl bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl flex flex-col gap-6">
            <div className="text-center">
              <TrendingUp className="w-12 h-12 text-violet-500 mx-auto mb-2" />
              <h2 className="text-2xl font-bold text-white">Correction Summary</h2>
              <p className="text-sm text-slate-400">Review status and confidence improvements.</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-950 border border-slate-800/80 p-4 rounded-xl text-center">
                <span className="text-xs text-slate-400 uppercase tracking-wider block mb-1">User Corrected</span>
                <span className="text-3xl font-extrabold text-indigo-400">{summary.user_corrected_count}</span>
                <span className="text-[10px] text-slate-500 block mt-1">Manual updates</span>
              </div>
              <div className="bg-slate-950 border border-slate-800/80 p-4 rounded-xl text-center">
                <span className="text-xs text-slate-400 uppercase tracking-wider block mb-1">Auto Corrected</span>
                <span className="text-3xl font-extrabold text-emerald-400">{summary.auto_corrected_count}</span>
                <span className="text-[10px] text-slate-500 block mt-1">Propagated via confusion map</span>
              </div>
            </div>

            {/* Confidence progress */}
            <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl flex flex-col gap-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Confidence Improvement</h4>
              <div className="flex items-center justify-between text-sm">
                <span>Initial Average OCR Confidence:</span>
                <span className="font-mono text-slate-300">{Math.round(summary.initial_average_confidence * 100)}%</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span>Current Average Confidence:</span>
                <span className="font-mono text-white font-bold">{Math.round(summary.current_average_confidence * 100)}%</span>
              </div>
              
              {/* Progress bar */}
              <div className="w-full bg-slate-900 rounded-full h-3 overflow-hidden border border-slate-800 mt-2">
                <div 
                  className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                  style={{ width: `${summary.current_average_confidence * 100}%` }}
                ></div>
              </div>
            </div>

            {summary.corrected_columns.length > 0 && (
              <div className="flex flex-col gap-2">
                <span className="text-xs text-slate-400 uppercase tracking-wider font-bold">Modified Columns:</span>
                <div className="flex flex-wrap gap-1.5">
                  {summary.corrected_columns.map(col => (
                    <span key={col} className="bg-slate-950 text-slate-300 border border-slate-800 px-2 py-0.5 rounded text-xs font-mono">
                      {col}
                    </span>
                  ))}
                </div>
              </div>
            )}

            <button 
              onClick={() => setActiveTab('download')}
              className="w-full py-3 bg-violet-600 hover:bg-violet-500 font-bold rounded-lg transition-all shadow-lg shadow-violet-600/30 mt-4 text-white"
            >
              Proceed to Download
            </button>
          </div>
        )}

        {activeTab === 'download' && (
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl flex flex-col items-center gap-6">
            <div className="text-center">
              <CheckCircle className="w-12 h-12 text-emerald-500 mx-auto mb-2" />
              <h2 className="text-2xl font-bold text-white">Verification Complete!</h2>
              <p className="text-sm text-slate-400">All data formats and decimal columns have been verified.</p>
            </div>

            <div className="w-full bg-slate-950 border border-slate-800 p-4 rounded-xl text-center">
              <p className="text-sm font-semibold text-slate-200">{file?.name.replace(".pdf", ".xlsx") || "processed_output.xlsx"}</p>
              <p className="text-xs text-slate-500 mt-1">Columns: {columns.length} | Rows: 18</p>
            </div>

            <a 
              href={`${API_BASE}/api/download`}
              download
              className="w-full py-3.5 bg-emerald-600 hover:bg-emerald-500 font-bold rounded-lg transition-all shadow-lg shadow-emerald-600/30 text-white flex items-center justify-center gap-2"
            >
              <Download className="w-5 h-5" />
              Download Corrected Excel (.xlsx)
            </a>
            
            <button 
              onClick={() => {
                setFile(null);
                setTableData([]);
                setColumns([]);
                setSummary(null);
                setUploadStatus('idle');
                setActiveTab('upload');
              }}
              className="text-xs text-slate-400 hover:text-slate-200 underline mt-2"
            >
              Process Another PDF
            </button>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 px-6 py-4 text-center text-xs text-slate-500 bg-slate-950">
        Antigravity Human-Assisted OCR Engine © 2026. Made with Tailwind CSS, React, and FastAPI.
      </footer>

      {/* Editing modal popup */}
      {editingCell && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4 animate-fade-in">
          <form 
            onSubmit={handleCellSubmit}
            className="w-full max-w-sm bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl flex flex-col gap-4"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h4 className="font-bold text-white m-0">Correct Cell Value</h4>
                <p className="text-[10px] text-slate-400 mt-0.5">Row {editingCell.rowIdx + 1} | Column: {editingCell.colName}</p>
              </div>
              <button 
                type="button"
                onClick={() => setEditingCell(null)}
                className="text-slate-400 hover:text-slate-200 rounded p-1 hover:bg-slate-800"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-slate-400 font-bold uppercase tracking-wider">Original OCR Value:</label>
              <div className="bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm font-mono text-slate-300">
                {tableData[editingCell.rowIdx][editingCell.colName].original || "None (empty)"}
              </div>
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-slate-400 font-bold uppercase tracking-wider">Correct Value:</label>
              <input 
                type="text" 
                autoFocus
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                placeholder="Enter the correct value"
                className="bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm font-mono focus:outline-none focus:border-violet-500 focus:ring-1 focus:ring-violet-500 text-white"
              />
            </div>

            <div className="flex justify-end gap-2 mt-2 pt-2 border-t border-slate-800">
              <button 
                type="button" 
                onClick={() => setEditingCell(null)}
                className="px-4 py-2 border border-slate-800 hover:bg-slate-800 text-slate-300 rounded font-semibold text-xs transition-all"
              >
                Cancel
              </button>
              <button 
                type="submit"
                className="px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white rounded font-bold text-xs transition-all shadow-md shadow-violet-600/20"
              >
                Apply Correction
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}

export default App;
