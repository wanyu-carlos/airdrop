/** 主应用组件 */
import React, { useState } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  AppBar,
  Toolbar,
  Typography,
  Container,
  Tabs,
  Tab,
  Box,
} from '@mui/material';
import Dashboard from './components/Dashboard';
import Projects from './components/Projects';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
});

function TabPanel({ children, value, index }) {
  return (
    <div role="tabpanel" hidden={value !== index}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

function App() {
  const [tabValue, setTabValue] = useState(0);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            空投自动化系统
          </Typography>
        </Toolbar>
      </AppBar>
      <Container maxWidth="xl">
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mt: 2 }}>
          <Tabs value={tabValue} onChange={handleTabChange}>
            <Tab label="仪表盘" />
            <Tab label="项目" />
            <Tab label="任务" />
            <Tab label="收益" />
            <Tab label="里程碑" />
          </Tabs>
        </Box>
        <TabPanel value={tabValue} index={0}>
          <Dashboard />
        </TabPanel>
        <TabPanel value={tabValue} index={1}>
          <Projects />
        </TabPanel>
        <TabPanel value={tabValue} index={2}>
          <Typography>任务管理（开发中）</Typography>
        </TabPanel>
        <TabPanel value={tabValue} index={3}>
          <Typography>收益追踪（开发中）</Typography>
        </TabPanel>
        <TabPanel value={tabValue} index={4}>
          <Typography>里程碑管理（开发中）</Typography>
        </TabPanel>
      </Container>
    </ThemeProvider>
  );
}

export default App;

