import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Upload, 
  File as FileIcon, 
  Trash2, 
  Loader2, 
  CheckCircle2, 
  Circle,
  ArrowRight
} from 'lucide-react';
import { api } from '../services/api';

export function AddClaimPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState<'form' | 'processing'>('form');
  const [processingState, setProcessingState] = useState(0);

  const [claimType, setClaimType] = useState('Health Insurance');
  const [formData, setFormData] = useState<any>({});
  
  const [files, setFiles] = useState<File[]>([]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFiles(prev => [...prev, ...Array.from(e.target.files as FileList)]);
    }
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStep('processing');
    
    // Simulate processing states
    setProcessingState(1); // info received
    await new Promise(r => setTimeout(r, 600));
    setProcessingState(2); // docs uploaded
    await new Promise(r => setTimeout(r, 1000));
    setProcessingState(3); // analyzing docs
    await new Promise(r => setTimeout(r, 1000));
    setProcessingState(4); // risk assessment
    
    // Actually call backend
    const fullData = { ...formData, claimType };
    const newClaimId = await api.uploadClaim(files, fullData);
    
    setProcessingState(5); // decision prepared
    await new Promise(r => setTimeout(r, 600));
    
    navigate(`/claims/${newClaimId}`);
  };

  if (step === 'processing') {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] bg-white rounded-xl border border-slate-200 shadow-sm p-12">
        <Loader2 className="w-16 h-16 text-primary-600 animate-spin mb-6" />
        <h2 className="text-2xl font-bold text-slate-800 mb-2">CLAIM UNDER ANALYSIS</h2>
        <p className="text-slate-500 mb-8 font-medium">Please wait while the AI RAG system processes this claim.</p>

        <div className="space-y-4 w-full max-w-md bg-slate-50 p-6 rounded-lg border border-slate-100">
          <ProcessingItem label="Claim information received" status={processingState >= 1 ? 'done' : 'waiting'} />
          <ProcessingItem label="Documents uploaded" status={processingState >= 2 ? 'done' : 'waiting'} />
          <ProcessingItem label="Analyzing documents" status={processingState === 2 ? 'active' : processingState > 2 ? 'done' : 'waiting'} />
          <ProcessingItem label="Generating risk assessment" status={processingState === 3 ? 'active' : processingState > 3 ? 'done' : 'waiting'} />
          <ProcessingItem label="Preparing claim decision" status={processingState === 4 ? 'active' : processingState > 4 ? 'done' : 'waiting'} />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6 pb-12">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Add New Claim</h1>
        <p className="text-sm text-slate-500 mt-1">Enter claim details and upload supporting documents.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8">
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
          <h2 className="text-lg font-semibold text-slate-800 mb-6 border-b border-slate-100 pb-2">Basic Information</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <InputField label="Policy Number" required onChange={v => setFormData({...formData, policyNumber: v})} />
            <InputField label="Claimant Name" required onChange={v => setFormData({...formData, claimantName: v})} />
            <div className="flex flex-col">
              <label className="text-sm font-medium text-slate-700 mb-1">Claim Type <span className="text-red-500">*</span></label>
              <select 
                className="px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm"
                value={claimType}
                onChange={(e) => setClaimType(e.target.value)}
                required
              >
                <option value="Health Insurance">Health Insurance</option>
                <option value="Road Accident">Road Accident</option>
                <option value="Life Insurance">Life Insurance</option>
              </select>
            </div>
            <InputField label="Incident Date" type="date" required onChange={v => setFormData({...formData, incidentDate: v})} />
            <InputField label="Claim Amount (₹)" type="number" required onChange={v => setFormData({...formData, claimAmount: v})} />
          </div>
          <div className="mt-6">
            <label className="text-sm font-medium text-slate-700 mb-1 block">Incident Description <span className="text-red-500">*</span></label>
            <textarea 
              rows={3} 
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm"
              required
              onChange={e => setFormData({...formData, description: e.target.value})}
            ></textarea>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
          <h2 className="text-lg font-semibold text-slate-800 mb-6 border-b border-slate-100 pb-2">Specific Details</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {claimType === 'Health Insurance' && (
              <>
                <InputField label="Hospital Name" onChange={v => setFormData({...formData, hospitalName: v})} />
                <InputField label="Admission Date" type="date" onChange={v => setFormData({...formData, admissionDate: v})} />
                <InputField label="Discharge Date" type="date" onChange={v => setFormData({...formData, dischargeDate: v})} />
                <InputField label="Treatment Details" onChange={v => setFormData({...formData, treatmentDetails: v})} />
                <InputField label="Medical Expenses (₹)" type="number" onChange={v => setFormData({...formData, medicalExpenses: v})} />
              </>
            )}
            {claimType === 'Road Accident' && (
              <>
                <InputField label="Vehicle Number" onChange={v => setFormData({...formData, vehicleNumber: v})} />
                <InputField label="Accident Location" onChange={v => setFormData({...formData, accidentLocation: v})} />
                <InputField label="Accident Date/Time" type="datetime-local" onChange={v => setFormData({...formData, accidentTime: v})} />
                <InputField label="Damage Amount (₹)" type="number" onChange={v => setFormData({...formData, damageAmount: v})} />
                <div className="md:col-span-2">
                  <label className="text-sm font-medium text-slate-700 mb-1 block">Accident Description</label>
                  <textarea rows={2} className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 text-sm" onChange={e => setFormData({...formData, accidentDescription: e.target.value})}></textarea>
                </div>
              </>
            )}
            {claimType === 'Life Insurance' && (
              <>
                <InputField label="Date of Death" type="date" onChange={v => setFormData({...formData, dateOfDeath: v})} />
                <InputField label="Cause of Death" onChange={v => setFormData({...formData, causeOfDeath: v})} />
                <InputField label="Nominee Name" onChange={v => setFormData({...formData, nomineeName: v})} />
                <InputField label="Relationship with Policyholder" onChange={v => setFormData({...formData, relationship: v})} />
              </>
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
          <h2 className="text-lg font-semibold text-slate-800 mb-6 border-b border-slate-100 pb-2">Supporting Documents</h2>
          
          <div className="flex flex-col items-center justify-center p-8 border-2 border-dashed border-slate-300 rounded-xl bg-slate-50 hover:bg-slate-100 transition-colors">
            <Upload className="w-10 h-10 text-primary-500 mb-4" />
            <h3 className="text-md font-medium text-slate-800 mb-1">Drag & drop PDF files here</h3>
            <p className="text-sm text-slate-500 mb-4">or</p>
            <label className="cursor-pointer bg-white border border-slate-300 text-slate-700 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-50 transition-colors">
              Browse Files
              <input type="file" multiple accept=".pdf" className="hidden" onChange={handleFileChange} />
            </label>
          </div>

          {files.length > 0 && (
            <div className="mt-6 space-y-3">
              <p className="text-sm font-medium text-slate-700">Uploaded ({files.length}):</p>
              {files.map((f, i) => (
                <div key={i} className="flex items-center justify-between p-3 bg-white border border-slate-200 rounded-lg shadow-sm">
                  <div className="flex items-center gap-3">
                    <div className="p-2 bg-red-50 rounded text-red-500">
                      <FileIcon className="w-5 h-5" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-800 truncate max-w-[200px] sm:max-w-xs">{f.name}</p>
                      <p className="text-xs text-slate-500">{(f.size / 1024 / 1024).toFixed(2)} MB</p>
                    </div>
                  </div>
                  <button type="button" onClick={() => removeFile(i)} className="p-2 text-slate-400 hover:text-red-500 hover:bg-red-50 rounded-md transition-colors">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="flex justify-end pt-4">
          <button 
            type="submit" 
            className="flex items-center bg-primary-600 hover:bg-primary-700 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-sm"
          >
            Submit Claim
            <ArrowRight className="w-5 h-5 ml-2" />
          </button>
        </div>
      </form>
    </div>
  );
}

function InputField({ label, type = 'text', required = false, onChange }: { label: string, type?: string, required?: boolean, onChange?: (val: string) => void }) {
  return (
    <div className="flex flex-col">
      <label className="text-sm font-medium text-slate-700 mb-1">
        {label} {required && <span className="text-red-500">*</span>}
      </label>
      <input 
        type={type} 
        required={required}
        onChange={(e) => onChange && onChange(e.target.value)}
        className="px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 text-sm"
      />
    </div>
  );
}

function ProcessingItem({ label, status }: { label: string, status: 'waiting' | 'active' | 'done' }) {
  return (
    <div className="flex items-center gap-3">
      {status === 'done' && <CheckCircle2 className="w-5 h-5 text-emerald-500" />}
      {status === 'active' && <Loader2 className="w-5 h-5 text-primary-500 animate-spin" />}
      {status === 'waiting' && <Circle className="w-5 h-5 text-slate-300" />}
      <span className={`text-sm ${status === 'active' ? 'font-medium text-primary-700' : status === 'done' ? 'text-slate-700' : 'text-slate-400'}`}>
        {label}
      </span>
    </div>
  );
}
