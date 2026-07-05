export default function FileUpload({ files, onFilesChange }) {
  const handleFiles = (event) => {
    onFilesChange(Array.from(event.target.files || []));
  };

  return (
    <div>
      <label className="mb-2 block text-xs font-medium text-slate-400">Source Files</label>
      <label className="flex min-h-36 cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-blue-300/25 bg-blue-400/[0.035] px-4 text-center transition hover:border-blue-300/50 hover:bg-blue-400/[0.06]">
        <input className="sr-only" type="file" multiple onChange={handleFiles} />
        <span className="text-sm font-medium text-slate-200">Drop financial files here</span>
        <span className="mt-1 text-xs text-slate-500">or browse PDF, XLSX, PPTX, CSV</span>
        {files.length > 0 && (
          <span className="mt-4 max-w-full truncate rounded-full bg-white/[0.06] px-3 py-1 text-xs text-blue-100">
            {files.length} file{files.length > 1 ? "s" : ""} attached
          </span>
        )}
      </label>
    </div>
  );
}
