import { useState } from "react";

/**
 * Clean helper to format currency numbers to compact string.
 */
function formatCurrency(val) {
  return `$${Math.round(val).toLocaleString()}`;
}

/**
 * SvgLineChart
 * Renders a combined area/line chart with a historical vs forecast divider.
 */
export function SvgLineChart({ 
  historicalData = [], 
  forecastData = [], 
  historicalLabels = [], 
  forecastLabels = [],
  title = "Revenue Projections",
  colorTone = "blue"
}) {
  const [hoveredIdx, setHoveredIdx] = useState(null);

  // Combine datasets
  const allLabels = [...historicalLabels, ...forecastLabels];
  const allData = [...historicalData, ...forecastData];
  const totalLength = allData.length;
  
  if (totalLength === 0) return <div className="text-slate-400 text-xs">No data to display</div>;

  const minVal = Math.min(...allData) * 0.9;
  const maxVal = Math.max(...allData) * 1.1;
  const range = maxVal - minVal || 1.0;

  // SVG parameters (Updated for maximum clarity and breathing room)
  const width = 500;
  const height = 260;
  const paddingLeft = 60;
  const paddingRight = 15;
  const paddingTop = 25;
  const paddingBottom = 35;

  const chartWidth = width - paddingLeft - paddingRight;
  const chartHeight = height - paddingTop - paddingBottom;

  // Scale functions
  const getX = (index) => paddingLeft + (index / (totalLength - 1)) * chartWidth;
  const getY = (val) => height - paddingBottom - ((val - minVal) / range) * chartHeight;

  // Generate paths
  let histPathPoints = [];
  let forePathPoints = [];
  
  for (let i = 0; i < totalLength; i++) {
    const x = getX(i);
    const y = getY(allData[i]);
    
    if (i < historicalData.length) {
      histPathPoints.push(`${x},${y}`);
    }
    // Forecast path connects to the last historical point
    if (i >= historicalData.length - 1) {
      forePathPoints.push(`${x},${y}`);
    }
  }

  // Draw Area fill paths
  const histAreaPoints = histPathPoints.length > 0 
    ? `${histPathPoints[0].split(',')[0]},${height - paddingBottom} ` + histPathPoints.join(' ') + ` ${histPathPoints[histPathPoints.length - 1].split(',')[0]},${height - paddingBottom}`
    : "";

  const foreAreaPoints = forePathPoints.length > 0
    ? `${forePathPoints[0].split(',')[0]},${height - paddingBottom} ` + forePathPoints.join(' ') + ` ${forePathPoints[forePathPoints.length - 1].split(',')[0]},${height - paddingBottom}`
    : "";

  // Divider X Coordinate
  const dividerX = historicalData.length > 0 ? getX(historicalData.length - 1) : paddingLeft;

  // Colors based on tone
  const primaryColor = colorTone === "blue" ? "#3b82f6" : colorTone === "green" ? "#10b981" : "#8b5cf6";
  const gradId = `areaGrad-${colorTone}`;

  return (
    <div className="relative rounded-xl border border-white/5 bg-[#0a1220]/60 p-4">
      <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">{title}</h3>
      
      <div className="relative">
        <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} className="overflow-visible">
          <defs>
            <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={primaryColor} stopOpacity="0.25" />
              <stop offset="100%" stopColor={primaryColor} stopOpacity="0.0" />
            </linearGradient>
          </defs>

          {/* Grid lines (horizontal) - styled brighter and clearer */}
          {[0, 0.25, 0.5, 0.75, 1].map((ratio, idx) => {
            const y = height - paddingBottom - ratio * chartHeight;
            const gridVal = minVal + ratio * range;
            return (
              <g key={idx}>
                <line 
                  x1={paddingLeft} 
                  y1={y} 
                  x2={width - paddingRight} 
                  y2={y} 
                  stroke="rgba(255,255,255,0.08)" 
                  strokeWidth="1.2" 
                />
                <text 
                  x={paddingLeft - 8} 
                  y={y + 4} 
                  fill="#cbd5e1" 
                  fontSize="10" 
                  fontWeight="500"
                  textAnchor="end"
                >
                  {formatCurrency(gridVal)}
                </text>
              </g>
            );
          })}

          {/* X Axis Labels - enlarged and made clearer */}
          {allLabels.map((lbl, idx) => {
            const x = getX(idx);
            // Hide some labels if series is dense to prevent overlap
            if (totalLength > 8 && idx % 2 !== 0 && idx !== totalLength - 1 && idx !== 0) return null;
            return (
              <text 
                key={idx} 
                x={x} 
                y={height - paddingBottom + 18} 
                fill="#cbd5e1" 
                fontSize="10" 
                fontWeight="500"
                textAnchor="middle"
              >
                {lbl}
              </text>
            );
          })}

          {/* Fills under curve */}
          {histAreaPoints && (
            <polygon points={histAreaPoints} fill={`url(#${gradId})`} />
          )}
          {foreAreaPoints && (
            <polygon points={foreAreaPoints} fill={`url(#${gradId})`} opacity="0.4" />
          )}

          {/* Historical vs Forecast Divider line */}
          <line 
            x1={dividerX} 
            y1={paddingTop - 5} 
            x2={dividerX} 
            y2={height - paddingBottom + 5} 
            stroke="rgba(255,255,255,0.3)" 
            strokeDasharray="4,4" 
            strokeWidth="1.5" 
          />
          <text 
            x={dividerX - 8} 
            y={paddingTop + 5} 
            fill="#cbd5e1" 
            fontSize="9" 
            textAnchor="end"
            fontWeight="700"
          >
            HISTORICAL
          </text>
          <text 
            x={dividerX + 8} 
            y={paddingTop + 5} 
            fill="#10b981" 
            fontSize="9" 
            textAnchor="start"
            fontWeight="700"
          >
            FORECAST
          </text>

          {/* Line paths - thicker paths for maximum clarity */}
          {histPathPoints.length > 0 && (
            <polyline 
              points={histPathPoints.join(' ')} 
              fill="none" 
              stroke={primaryColor} 
              strokeWidth="3.5" 
            />
          )}
          {forePathPoints.length > 0 && (
            <polyline 
              points={forePathPoints.join(' ')} 
              fill="none" 
              stroke="#10b981" 
              strokeWidth="3.5" 
              strokeDasharray="1,1" 
            />
          )}

          {/* Interactive hover circles */}
          {allData.map((val, idx) => {
            const x = getX(idx);
            const y = getY(val);
            const isForecast = idx >= historicalData.length;
            const ptColor = isForecast ? "#10b981" : primaryColor;

            return (
              <g key={idx}>
                {/* Larger transparent hover capture circle */}
                <circle 
                  cx={x} 
                  cy={y} 
                  r="16" 
                  fill="transparent" 
                  style={{ cursor: 'pointer' }}
                  onMouseEnter={() => setHoveredIdx(idx)}
                  onMouseLeave={() => setHoveredIdx(null)}
                />
                {/* Visible node point */}
                <circle 
                  cx={x} 
                  cy={y} 
                  r={hoveredIdx === idx ? "6" : "4.5"} 
                  fill={ptColor} 
                  stroke="#05070d" 
                  strokeWidth="2" 
                  pointerEvents="none"
                />
              </g>
            );
          })}
        </svg>

        {/* Floating HTML Tooltip */}
        {hoveredIdx !== null && (
          <div 
            className="absolute rounded-lg border border-white/10 bg-slate-900/95 px-2.5 py-1.5 text-xs text-white shadow-xl backdrop-blur-sm pointer-events-none"
            style={{
              left: `${Math.min(width - 120, Math.max(10, getX(hoveredIdx) - 50))}px`,
              top: `${Math.min(height - 70, Math.max(10, getY(allData[hoveredIdx]) - 60))}px`
            }}
          >
            <p className="text-[10px] font-semibold text-slate-400 uppercase">{allLabels[hoveredIdx]}</p>
            <p className="font-bold mt-0.5 text-slate-100">
              {formatCurrency(allData[hoveredIdx])}
              <span className={`ml-1.5 text-[10px] ${hoveredIdx >= historicalData.length ? "text-emerald-400" : "text-blue-400"}`}>
                ({hoveredIdx >= historicalData.length ? "Forecast" : "Actual"})
              </span>
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

/**
 * SvgBarChart
 * Renders a sleek vertical bar chart.
 */
export function SvgBarChart({ 
  historicalData = [], 
  forecastData = [], 
  historicalLabels = [], 
  forecastLabels = [],
  title = "Profit Trend" 
}) {
  const [hoveredIdx, setHoveredIdx] = useState(null);

  const allLabels = [...historicalLabels, ...forecastLabels];
  const allData = [...historicalData, ...forecastData];
  const totalLength = allData.length;

  if (totalLength === 0) return <div className="text-slate-400 text-xs">No data to display</div>;

  const maxVal = Math.max(...allData) * 1.15;
  // Handle positive/negative bounds
  const minVal = Math.min(0, Math.min(...allData) * 1.1);
  const range = maxVal - minVal || 1.0;

  // SVG parameters (Updated for clarity)
  const width = 500;
  const height = 260;
  const paddingLeft = 60;
  const paddingRight = 15;
  const paddingTop = 25;
  const paddingBottom = 35;

  const chartWidth = width - paddingLeft - paddingRight;
  const chartHeight = height - paddingTop - paddingBottom;

  const getX = (index) => paddingLeft + (index / totalLength) * chartWidth;
  const getY = (val) => height - paddingBottom - ((val - minVal) / range) * chartHeight;
  const getZeroY = () => height - paddingBottom - ((0 - minVal) / range) * chartHeight;

  const barWidth = Math.max(8, (chartWidth / totalLength) * 0.6);

  return (
    <div className="relative rounded-xl border border-white/5 bg-[#0a1220]/60 p-4">
      <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">{title}</h3>

      <div className="relative">
        <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} className="overflow-visible">
          {/* Grid lines - styled brighter and clearer */}
          {[0, 0.25, 0.5, 0.75, 1].map((ratio, idx) => {
            const y = height - paddingBottom - ratio * chartHeight;
            const gridVal = minVal + ratio * range;
            return (
              <g key={idx}>
                <line 
                  x1={paddingLeft} 
                  y1={y} 
                  x2={width - paddingRight} 
                  y2={y} 
                  stroke="rgba(255,255,255,0.08)" 
                  strokeWidth="1.2" 
                />
                <text 
                  x={paddingLeft - 8} 
                  y={y + 4} 
                  fill="#cbd5e1" 
                  fontSize="10" 
                  fontWeight="500"
                  textAnchor="end"
                >
                  {formatCurrency(gridVal)}
                </text>
              </g>
            );
          })}

          {/* Zero baseline */}
          <line 
            x1={paddingLeft} 
            y1={getZeroY()} 
            x2={width - paddingRight} 
            y2={getZeroY()} 
            stroke="rgba(255,255,255,0.22)" 
            strokeWidth="1.5" 
          />

          {/* Columns */}
          {allData.map((val, idx) => {
            const isForecast = idx >= historicalData.length;
            const x = getX(idx) + (chartWidth / totalLength - barWidth) / 2;
            const zeroY = getZeroY();
            const valY = getY(val);

            // Determine bar coordinates
            const y = val >= 0 ? valY : zeroY;
            const barHeight = Math.abs(valY - zeroY) || 2; 

            const isHovered = hoveredIdx === idx;
            const barFill = isForecast 
              ? (isHovered ? "#34d399" : "#10b981") 
              : (isHovered ? "#60a5fa" : "#3b82f6");

            return (
              <g key={idx}>
                {/* Column Rectangle */}
                <rect 
                  x={x} 
                  y={y} 
                  width={barWidth} 
                  height={barHeight} 
                  fill={barFill} 
                  rx="3" 
                  style={{ transition: 'all 0.15s ease', cursor: 'pointer' }}
                  onMouseEnter={() => setHoveredIdx(idx)}
                  onMouseLeave={() => setHoveredIdx(null)}
                />
                
                {/* X axis labels centered below columns - enlarged and brighter */}
                {idx % 2 === 0 || totalLength < 8 ? (
                  <text 
                    x={x + barWidth / 2} 
                    y={height - paddingBottom + 18} 
                    fill="#cbd5e1" 
                    fontSize="10" 
                    fontWeight="500"
                    textAnchor="middle"
                  >
                    {allLabels[idx]}
                  </text>
                ) : null}
              </g>
            );
          })}
        </svg>

        {/* Floating Tooltip */}
        {hoveredIdx !== null && (
          <div 
            className="absolute rounded-lg border border-white/10 bg-slate-900/95 px-2.5 py-1.5 text-xs text-white shadow-xl backdrop-blur-sm pointer-events-none"
            style={{
              left: `${Math.min(width - 120, Math.max(10, getX(hoveredIdx) - 20))}px`,
              top: `${Math.min(height - 70, Math.max(10, getY(allData[hoveredIdx]) - 60))}px`
            }}
          >
            <p className="text-[10px] font-semibold text-slate-400 uppercase">{allLabels[hoveredIdx]}</p>
            <p className="font-bold mt-0.5 text-slate-100">
              {formatCurrency(allData[hoveredIdx])}
              <span className={`ml-1.5 text-[10px] ${hoveredIdx >= historicalData.length ? "text-emerald-400" : "text-blue-400"}`}>
                ({hoveredIdx >= historicalData.length ? "Forecast" : "Actual"})
              </span>
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
