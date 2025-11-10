/** 仪表盘组件 */
import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  CircularProgress,
} from '@mui/material';
import { getStats, getProfitSummary } from '../services/api';
import StatsCard from './StatsCard';
import ProfitChart from './ProfitChart';
import RecentTasks from './RecentTasks';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [profitSummary, setProfitSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 30000); // 每30秒刷新
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const [statsRes, profitRes] = await Promise.all([
        getStats(),
        getProfitSummary(),
      ]);
      setStats(statsRes.data);
      setProfitSummary(profitRes.data);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        仪表盘
      </Typography>

      <Grid container spacing={3} sx={{ mt: 1 }}>
        {/* 统计卡片 */}
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="总项目数"
            value={stats?.total_projects || 0}
            subtitle={`活跃: ${stats?.active_projects || 0}`}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="总任务数"
            value={stats?.total_tasks || 0}
            subtitle={`已完成: ${stats?.completed_tasks || 0}`}
            color="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="总收益 (USD)"
            value={`$${((stats?.total_profit_usd || 0) / 1000).toFixed(2)}K`}
            subtitle="累计收益"
            color="#ed6c02"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="里程碑"
            value={stats?.total_milestones || 0}
            subtitle={`已完成: ${stats?.completed_milestones || 0}`}
            color="#9c27b0"
          />
        </Grid>

        {/* 收益图表 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                收益趋势
              </Typography>
              <ProfitChart data={profitSummary} />
            </CardContent>
          </Card>
        </Grid>

        {/* 最近任务 */}
        <Grid item xs={12} md={4}>
          <RecentTasks />
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;

