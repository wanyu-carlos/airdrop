/** 最近任务组件 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  List,
  ListItem,
  ListItemText,
  Chip,
} from '@mui/material';
import { getTasks } from '../services/api';

const RecentTasks = () => {
  const [tasks, setTasks] = useState([]);

  useEffect(() => {
    loadTasks();
    const interval = setInterval(loadTasks, 10000); // 每10秒刷新
    return () => clearInterval(interval);
  }, []);

  const loadTasks = async () => {
    try {
      const res = await getTasks({ limit: 5 });
      setTasks(res.data);
    } catch (error) {
      console.error('Failed to load tasks:', error);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'running':
        return 'info';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          最近任务
        </Typography>
        <List>
          {tasks.length === 0 ? (
            <ListItem>
              <ListItemText primary="暂无任务" />
            </ListItem>
          ) : (
            tasks.map((task) => (
              <ListItem key={task.id}>
                <ListItemText
                  primary={task.task_type}
                  secondary={`项目 #${task.project_id} - ${task.wallet_address?.slice(0, 10)}...`}
                />
                <Chip
                  label={task.status}
                  color={getStatusColor(task.status)}
                  size="small"
                />
              </ListItem>
            ))
          )}
        </List>
      </CardContent>
    </Card>
  );
};

export default RecentTasks;

