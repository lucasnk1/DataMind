import React, { useCallback } from 'react';
import { CloudArrowUpIcon } from '@heroicons/react/24/solid';

export function FileUpload({ onProgress }) {
  const handleDrop = useCallback(
    async (e) => {
      e.preventDefault();
      
      const files = e.dataTransfer?.files || e.target.files;
      if (!files || files.length === 0) return;
      
      if (files.length > 5) {
        alert('Máximo de 5 arquivos permitidos');
        return;
      }
      
      const formData = new FormData();
      Array.from(files).forEach((file) => {
        formData.append('files', file);
      });
      
      try {
        const response = await fetch('http://localhost:8000/upload', {
          method: 'POST',
          body: formData,
        });
        
        if (!response.ok) {
          throw new Error('Erro ao enviar arquivos');
        }
        
        onProgress(0); // Reset progress
        // Força atualização do dashboard após upload
        if (window.fetchDataSummary) {
          window.fetchDataSummary();
        }
      } catch (error) {
        console.error('Error:', error);
        alert('Erro ao enviar arquivos: ' + error.message);
      }
    },
    [onProgress]
  );

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  return (
    <div
      className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center"
      onDrop={handleDrop}
      onDragOver={handleDragOver}
    >
      <CloudArrowUpIcon className="h-12 w-12 mx-auto text-gray-400" />
      <p className="mt-2 text-gray-600">
        Arraste até 5 arquivos aqui ou{' '}
        <label className="text-blue-500 cursor-pointer hover:text-blue-600">
          selecione do seu computador
          <input
            type="file"
            className="hidden"
            multiple
            accept=".csv,.xlsx,.parquet"
            onChange={handleDrop}
          />
        </label>
      </p>
      <p className="text-sm text-gray-500 mt-1">
        Formatos suportados: CSV, XLSX, Parquet
      </p>
    </div>
  );
}