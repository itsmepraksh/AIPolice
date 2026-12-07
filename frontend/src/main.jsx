import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;

async function responseError(response) {
  try {
    const body = await response.json();
    return body.detail || "The request could not be completed.";
  } catch {
    return "The request could not be completed.";
  }
}

function App() {
  const [apiStatus, setApiStatus] = useState("checking");
  const [selectedFile, setSelectedFile] = useState(null);
  const [state, setState] = useState("idle");
  const [message, setMessage] = useState("");
  const [report, setReport] = useState(null);

  useEffect(() => {
    fetch("/api/v1/health")
      .then((response) => (response.ok ? response.json() : Promise.reject()))
      .then((health) => setApiStatus(health.status))
      .catch(() => setApiStatus("unavailable"));
  }, []);

  function selectFile(event) {
    const file = event.target.files?.[0] || null;
    setReport(null);
    setMessage("");
    setState("idle");
    if (!file) { setSelectedFile(null); return; }
    if (!["image/jpeg", "image/png"].includes(file.type)) {
      setSelectedFile(null); setState("error"); setMessage("Select a JPEG or PNG image."); return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setSelectedFile(null); setState("error"); setMessage("The selected image is larger than 10 MiB."); return;
    }
    setSelectedFile(file);
  }

  async function submitUpload(event) {
    event.preventDefault();
    if (!selectedFile) { setState("error"); setMessage("Choose one JPEG or PNG image first."); return; }
    setState("processing"); setMessage(""); setReport(null);
    const formData = new FormData(); formData.append("file", selectedFile);
    try {
      const uploadResponse = await fetch("/api/v1/cases", { method: "POST", body: formData });
      if (!uploadResponse.ok) throw new Error(await responseError(uploadResponse));
      const created = await uploadResponse.json();
      const reportResponse = await fetch(`/api/v1/cases/${created.case_id}`);
      if (!reportResponse.ok) throw new Error(await responseError(reportResponse));
      setReport(await reportResponse.json()); setState("complete");
    } catch (error) { setState("error"); setMessage(error.message || "The upload could not be completed."); }
  }

  async function downloadReport() {
    try {
      const response = await fetch(`/api/v1/cases/${report.case_id}/report`);
      if (!response.ok) throw new Error(await responseError(response));
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `case-${report.case_id}.txt`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      setMessage(error.message || "The report could not be downloaded.");
    }
  }

  return (
    <main className="shell">
      <p className="eyebrow">Human-reviewed evidence workspace</p>
      <h1>Image Evidence Assistant</h1>
      <p className="intro">Record observable image facts and supported provenance information. This tool does not decide whether an image is real or fake.</p>
      <section className="status-card" aria-labelledby="upload-heading">
        <div className="section-heading"><div><p className="eyebrow">Step 1</p><h2 id="upload-heading">Upload one image</h2></div><p className="connection-status" role="status">Backend: <strong>{apiStatus}</strong></p></div>
        <form onSubmit={submitUpload}>
          <label className="file-picker"><span>Select JPEG or PNG</span><input type="file" accept="image/jpeg,image/png" onChange={selectFile} /></label>
          <p className="file-note">Maximum size: 10 MiB. The original image is not retained.</p>
          {selectedFile && <p className="selected-file">Selected: {selectedFile.name}</p>}
          <button type="submit" disabled={state === "processing"}>{state === "processing" ? "Checking image…" : "Create evidence record"}</button>
        </form>
        {message && <p className="message error" role="alert">{message}</p>}
      </section>
      {report && <Report report={report} onDownload={downloadReport} />}
    </main>
  );
}

function Report({ report, onDownload }) {
  const metadata = report.metadata_summary || { status: "unavailable", fields: {} };
  return (
    <section className="report" aria-labelledby="report-heading">
      <div className="report-header"><div><p className="eyebrow">Step 2</p><h2 id="report-heading">Evidence report</h2></div><div className="report-actions"><span className="outcome">{report.outcome}</span><button type="button" onClick={onDownload}>Download report</button></div></div>
      <p className="case-id">Case: {report.case_id}</p>
      <div className="facts-grid"><Fact label="Format" value={report.file_facts.format} /><Fact label="Dimensions" value={`${report.file_facts.dimensions.width} × ${report.file_facts.dimensions.height}`} /><Fact label="Size" value={`${report.file_facts.byte_size} bytes`} /><Fact label="Provenance" value={report.provenance.status} /></div>
      <div className="report-block"><h3>SHA-256</h3><code>{report.file_facts.sha256}</code></div>
      <div className="report-block"><h3>Metadata</h3><p>{metadata.status}</p>{Object.entries(metadata.fields || {}).map(([key, value]) => <p className="metadata-row" key={key}><span>{key}</span>{String(value)}</p>)}</div>
      <div className="report-block"><h3>Provenance</h3><p>{report.provenance.summary}</p></div>
      <div className="report-block limitations"><h3>Limitations</h3><ul>{report.limitations.map((limitation) => <li key={limitation}>{limitation}</li>)}</ul></div>
    </section>
  );
}

function Fact({ label, value }) { return <div className="fact"><span>{label}</span><strong>{value}</strong></div>; }

createRoot(document.getElementById("root")).render(<StrictMode><App /></StrictMode>);
