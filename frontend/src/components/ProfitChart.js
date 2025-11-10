/** 收益图表组件 */
import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ProfitChart = ({ data }) => {
  if (!data || !data.by_project) {
    return <div>暂无数据</div>;
  }

  // 转换数据格式用于图表显示
  const chartData = Object.entries(data.by_project).map(([projectId, info]) => ({
    project: `项目 ${projectId}`,
    value: info.usd_value,
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="project" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="value" stroke="#8884d8" name="收益 (USD)" />
      </LineChart>
    </ResponsiveContainer>
  );
};

export default ProfitChart;

