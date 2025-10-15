import React from 'react';
import Plot from 'react-plotly.js';

export function Dashboard({ dataSummary }) {
  if (!dataSummary) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <p className="text-gray-500">
          Carregue dados para visualizar o dashboard
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-semibold mb-4">Tabelas Carregadas</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {Object.entries(dataSummary.tables).map(([tableName, tableData]) => (
          <div key={tableName} className="border rounded-lg p-4">
            <h3 className="text-lg font-medium mb-2">{tableData.title || tableName}</h3>
            <div className="text-sm text-gray-600">
              <p>Linhas: {tableData.rows}</p>
              <p>Colunas: {tableData.columns.length}</p>
              <p>Colunas: {tableData.columns.join(', ')}</p>
              {tableData.correlations && tableData.correlations.length > 0 && (
                <div className="mt-2">
                  <span className="font-semibold">Possíveis chaves/correlações:</span>
                  <ul className="list-disc ml-4">
                    {tableData.correlations.map((corr, idx) => (
                      <li key={idx}>
                        Com <b>{corr.table}</b> pela coluna <b>{corr.column}</b> ({corr.type}, overlap: {corr.overlap}%)
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}