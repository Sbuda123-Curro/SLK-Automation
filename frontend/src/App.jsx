import { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE = import.meta.env.VITE_API_URL + '/api/v1';
const API_KEY = 'test-api-key-123';

function App() {
  const [tenders, setTenders] = useState([]);
  const [proposal, setProposal] = useState('');
  const [file, setFile] = useState(null);

  useEffect(() => {
    fetchTenders();
  }, []);

  const fetchTenders = async () => {
    const res = await axios.get(`${API_BASE}/tenders/`, {
      headers: { 'X-API-Key': API_KEY }
    });
    setTenders(res.data);
  };

  const scrapeTenders = async () => {
    await axios.post(`${API_BASE}/tenders/scrape`, {}, {
      headers: { 'X-API-Key': API_KEY }
    });
    alert('Scraping started in background. Refresh in a few seconds.');
    setTimeout(fetchTenders, 3000);
  };

  const summarizeTender = async (tenderId) => {
    await axios.post(`${API_BASE}/tenders/${tenderId}/summarize`, {}, {
      headers: { 'X-API-Key': API_KEY }
    });
    alert('Summarization queued. Refresh the list later.');
    setTimeout(fetchTenders, 2000);
  };

  const generateProposal = async (tenderId) => {
    const res = await axios.post(`${API_BASE}/proposals/${tenderId}`, {}, {
      headers: { 'X-API-Key': API_KEY }
    });
    setProposal(`Proposal generation started. Proposal ID: ${res.data.proposal_id}`);
    setTimeout(() => fetchProposal(res.data.proposal_id), 3000);
  };

  const fetchProposal = async (proposalId) => {
    const res = await axios.get(`${API_BASE}/proposals/${proposalId}`, {
      headers: { 'X-API-Key': API_KEY }
    });
    setProposal(res.data.content || 'Generating...');
  };

  const uploadDocument = async () => {
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    await axios.post(`${API_BASE}/vault/upload`, formData, {
      headers: { 'X-API-Key': API_KEY, 'Content-Type': 'multipart/form-data' }
    });
    alert('Document uploaded successfully');
    setFile(null);
  };

  return (
    <div className="app">
      <h1>Tender Automation Dashboard</h1>
      <button onClick={scrapeTenders}>Scrape New Tenders</button>
      <hr />

      <h2>Upload Compliance Document</h2>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={uploadDocument}>Upload</button>
      <hr />

      <h2>Tenders</h2>
      {tenders.map(tender => (
        <div key={tender.id} style={{ border: '1px solid #ccc', margin: '10px', padding: '10px' }}>
          <h3>{tender.title}</h3>
          <p><strong>Closing Date:</strong> {tender.closing_date || 'N/A'}</p>
          <p><strong>Summary:</strong> {tender.summary || 'Not summarized yet'}</p>
          <button onClick={() => summarizeTender(tender.id)}>Summarize</button>
          <button onClick={() => generateProposal(tender.id)}>Generate Proposal</button>
        </div>
      ))}

      {proposal && (
        <div>
          <h2>Generated Proposal</h2>
          <pre>{proposal}</pre>
        </div>
      )}
    </div>
  );
}

export default App;