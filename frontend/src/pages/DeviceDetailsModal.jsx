import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  Chip,
  List,
  ListItem,
  ListItemText,
  TextField,
  IconButton,
  Tooltip,
  Divider,
  Card,
  CardContent,
  Grid,
  Avatar,
  LinearProgress,
  Alert,
  Snackbar,
  Paper,
  Tabs,
  Tab,
  Badge,
  MenuItem,
  CircularProgress
} from '@mui/material';
import {
  Close as CloseIcon,
  Delete as DeleteIcon,
  Block as BlockIcon,
  PowerOff as PowerOffIcon,
  Message as MessageIcon,
  Computer as ComputerIcon,
  Speed as SpeedIcon,
  Memory as MemoryIcon,
  PlayArrow as PlayArrowIcon,
  Stop as StopIcon,
  Refresh as RefreshIcon,
  Settings as SettingsIcon,
  Security as SecurityIcon,
  List as ListIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Search as SearchIcon,
  History as HistoryIcon,
  Info as InfoIcon
} from '@mui/icons-material';


function DeviceDetailsModal({ open, onClose, device, onLock, onUpdateBlocklist, onUpdateProcList, onSendCommand }) {
  const [activeTab, setActiveTab] = useState(0);
  const [processSearch, setProcessSearch] = useState('');
  const [processFilter, setProcessFilter] = useState('all');
  const [localBlocklist, setLocalBlocklist] = useState([]);
  const [localProcList, setLocalProcList] = useState([]);
  const [newBlockItem, setNewBlockItem] = useState('');
  const [newProcItem, setNewProcItem] = useState('');
  const [killingPid, setKillingPid] = useState(null);
  const [killResult, setKillResult] = useState(null);
  const [blockingPid, setBlockingPid] = useState(null);
  const [blockResult, setBlockResult] = useState(null);
  const [logs, setLogs] = useState([]);
  const [logTypeFilter, setLogTypeFilter] = useState('all');
  const [logSearch, setLogSearch] = useState('');
  const [logsLoading, setLogsLoading] = useState(false);

  // Component mount effect
  useEffect(() => {
    console.log('=== DeviceDetailsModal MOUNTED ===');
    console.log('Device:', device);
    console.log('Device ID:', device?._id);
    console.log('Device Name:', device?.name);
  }, []);

  useEffect(() => {
    if (device) {
      setLocalBlocklist(device.blocklist || []);
      setLocalProcList(device.procList || []);
    }
  }, [device]);

  // Log when tab changes to Activity Log
  useEffect(() => {
    console.log('Tab changed to:', activeTab, 'Device:', device?._id);
    if (activeTab === 3) {
      console.log('Activity Log tab activated');
    }
  }, [activeTab, device?._id]);

  const handleKillProcess = async (proc) => {
    if (!device.isOnline) return;
    
    setKillingPid(proc.pid);
    try {
      const response = await fetch(`/api/devices/${device._id}/kill_process`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ process_name: proc.name })
      });
      
      if (response.ok) {
        setKillResult({ success: true, message: `Killed ${proc.name}` });
      } else {
        setKillResult({ success: false, message: `Failed to kill ${proc.name}` });
      }
    } catch {
      setKillResult({ success: false, message: `Error killing ${proc.name}` });
    } finally {
      setKillingPid(null);
    }
  };

  const handleBlockProcess = async (proc) => {
    if (!device.isOnline) return;
    
    setBlockingPid(proc.pid);
    try {
      const response = await fetch(`/api/devices/${device._id}/block_process`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ process_name: proc.name })
      });
      
      if (response.ok) {
        setBlockResult({ success: true, message: `Blocked ${proc.name}` });
      } else {
        setBlockResult({ success: false, message: `Failed to block ${proc.name}` });
      }
    } catch {
      setBlockResult({ success: false, message: `Error blocking ${proc.name}` });
    } finally {
      setBlockingPid(null);
    }
  };

  const handleKillAndBlockProcess = async (proc) => {
    await handleKillProcess(proc);
    setTimeout(() => handleBlockProcess(proc), 500);
  };

  const filteredProcesses = (device?.processes || [])
    .filter(proc => proc.name && proc.name.toLowerCase().includes(processSearch.toLowerCase()))
    .filter(proc => {
      if (processFilter === 'all') return true;
      if (processFilter === 'blocked') return (localProcList || []).includes(proc.name);
      if (processFilter === 'running') return !(localProcList || []).includes(proc.name);
      return true;
    });

  const getStatusColor = (status) => {
    return status === 'On' ? 'success' : 'error';
  };

  const getCPUColor = (cpu) => {
    if (cpu > 80) return 'error';
    if (cpu > 60) return 'warning';
    return 'success';
  };

  const getMemoryColor = (memory) => {
    if (memory > 80) return 'error';
    if (memory > 60) return 'warning';
    return 'success';
  };

  // Helper for log icon/color
  const getLogIcon = (type) => {
    switch (type) {
      case 'status': return <CheckCircleIcon color="success" />;
      case 'command': return <PlayArrowIcon color="primary" />;
      case 'error': return <ErrorIcon color="error" />;
      case 'exam_mode': return <SecurityIcon color="warning" />;
      case 'bulk_command': return <WarningIcon color="warning" />;
      default: return <InfoIcon color="info" />;
    }
  };

  if (!device) {
    console.log('DeviceDetailsModal: No device provided');
    return null;
  }
  
  console.log('DeviceDetailsModal: Device data:', {
    id: device._id,
    name: device.name,
    ip: device.ip,
    isOnline: device.isOnline
  });

  return (
    <>
      <Dialog 
        open={open} 
        onClose={onClose} 
        maxWidth="lg" 
        fullWidth
        PaperProps={{
          sx: {
            borderRadius: 3,
            overflow: 'hidden',
            boxShadow: 24
          }
        }}
      >
        {/* Enhanced Header */}
        <Box
          sx={{
            background: 'linear-gradient(135deg, #1976d2 0%, #1565c0 100%)',
            color: 'white',
            p: 3,
            position: 'relative',
            overflow: 'hidden'
          }}
        >
          <Box
            sx={{
              position: 'absolute',
              top: -20,
              right: -20,
              width: 80,
              height: 80,
              borderRadius: '50%',
              background: 'rgba(255, 255, 255, 0.1)',
              animation: 'float 6s ease-in-out infinite'
            }}
          />
          
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Avatar
                sx={{
                  width: 60,
                  height: 60,
                  bgcolor: 'rgba(255, 255, 255, 0.2)',
                  border: '3px solid rgba(255, 255, 255, 0.3)'
                }}
              >
                <ComputerIcon sx={{ fontSize: 30 }} />
              </Avatar>
              <Box>
                <Typography variant="h5" sx={{ fontWeight: 700, mb: 0.5 }}>
                  {device.name}
                </Typography>
                <Typography variant="body1" sx={{ opacity: 0.9 }}>
                  {device.ip} • {device.lab || 'Unknown Lab'}
                </Typography>
              </Box>
            </Box>
            
            <IconButton
              onClick={onClose}
              sx={{ 
                color: 'white',
                '&:hover': { bgcolor: 'rgba(255, 255, 255, 0.1)' }
              }}
            >
              <CloseIcon />
            </IconButton>
          </Box>
        </Box>

        <DialogContent sx={{ p: 0 }}>
          {/* Status Overview */}
          <Box sx={{ p: 3, bgcolor: 'grey.50' }}>
            <Grid container spacing={3}>
              <Grid xs={12} sm={6} md={3}>
                <Card sx={{ 
                  bgcolor: 'white',
                  borderRadius: 3,
                  boxShadow: 2,
                  transition: 'transform 0.2s',
                  '&:hover': { transform: 'translateY(-2px)' }
                }}>
                  <CardContent sx={{ textAlign: 'center', p: 2 }}>
                    <Chip
                      icon={device.isOnline ? <CheckCircleIcon /> : <ErrorIcon />}
                      label={device.isOnline ? '🟢 Online' : '🔴 Offline'}
                      color={getStatusColor(device.status)}
                      sx={{ mb: 1, fontWeight: 600 }}
                    />
                    <Typography variant="body2" color="text.secondary" component="div">
                      Status
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid xs={12} sm={6} md={3}>
                <Card sx={{ 
                  bgcolor: 'white',
                  borderRadius: 3,
                  boxShadow: 2,
                  transition: 'transform 0.2s',
                  '&:hover': { transform: 'translateY(-2px)' }
                }}>
                  <CardContent sx={{ textAlign: 'center', p: 2 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mb: 1 }}>
                      <SpeedIcon sx={{ color: getCPUColor(device.cpu), mr: 1 }} />
                      <Typography variant="h6" sx={{ fontWeight: 700, color: getCPUColor(device.cpu) }}>
                        {device.cpu || '--'}%
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" component="div">
                      CPU Usage
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={device.cpu || 0} 
                      color={getCPUColor(device.cpu)}
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                    />
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid xs={12} sm={6} md={3}>
                <Card sx={{ 
                  bgcolor: 'white',
                  borderRadius: 3,
                  boxShadow: 2,
                  transition: 'transform 0.2s',
                  '&:hover': { transform: 'translateY(-2px)' }
                }}>
                  <CardContent sx={{ textAlign: 'center', p: 2 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mb: 1 }}>
                      <MemoryIcon sx={{ color: getMemoryColor(device.memory), mr: 1 }} />
                      <Typography variant="h6" sx={{ fontWeight: 700, color: getMemoryColor(device.memory) }}>
                        {device.memory || '--'}%
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" component="div">
                      Memory Usage
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={device.memory || 0} 
                      color={getMemoryColor(device.memory)}
                      sx={{ mt: 1, height: 6, borderRadius: 3 }}
                    />
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid xs={12} sm={6} md={3}>
                <Card sx={{ 
                  bgcolor: 'white',
                  borderRadius: 3,
                  boxShadow: 2,
                  transition: 'transform 0.2s',
                  '&:hover': { transform: 'translateY(-2px)' }
                }}>
                  <CardContent sx={{ textAlign: 'center', p: 2 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mb: 1 }}>
                      <PlayArrowIcon sx={{ color: 'primary.main', mr: 1 }} />
                      <Typography variant="h6" sx={{ fontWeight: 700, color: 'primary.main' }}>
                        {device.processes?.length || 0}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" component="div">
                      Running Processes
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Box>

          {/* Tabs */}
          <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
            <Tabs 
              value={activeTab} 
              onChange={(_, newValue) => {
                console.log('=== TAB CHANGE ===');
                console.log('From tab:', activeTab, 'To tab:', newValue);
                console.log('Device ID:', device?._id);
                setActiveTab(newValue);
              }}
              sx={{ px: 3 }}
            >
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <ListIcon />
                    Processes
                    <Badge badgeContent={device.processes?.length || 0} color="primary" />
                  </Box>
                } 
              />
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <SecurityIcon />
                    Security
                  </Box>
                } 
              />
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <SettingsIcon />
                    Settings
                  </Box>
                } 
              />
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <HistoryIcon />
                    Activity Log
                  </Box>
                } 
              />
            </Tabs>
          </Box>

          {/* Tab Content */}
          <Box sx={{ p: 3 }}>
            {activeTab === 0 && (
              <Box>
                <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
                  🖥️ Running Processes
                </Typography>
                
                {/* Search and Filter */}
                <Box sx={{ display: 'flex', gap: 2, mb: 3, flexWrap: 'wrap' }}>
                  <TextField
                    label="Search processes"
                    variant="outlined"
                    size="small"
                    value={processSearch}
                    onChange={(e) => setProcessSearch(e.target.value)}
                    sx={{ minWidth: 200, flex: 1 }}
                    InputProps={{
                      startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
                    }}
                  />
                  
                  <Button
                    variant={processFilter === 'all' ? 'contained' : 'outlined'}
                    onClick={() => setProcessFilter('all')}
                    size="small"
                  >
                    All
                  </Button>
                  <Button
                    variant={processFilter === 'running' ? 'contained' : 'outlined'}
                    onClick={() => setProcessFilter('running')}
                    size="small"
                  >
                    Running
                  </Button>
                  <Button
                    variant={processFilter === 'blocked' ? 'contained' : 'outlined'}
                    onClick={() => setProcessFilter('blocked')}
                    size="small"
                  >
                    Blocked
                  </Button>
                </Box>

                {/* Process List */}
                <Paper sx={{ maxHeight: 400, overflow: 'auto', borderRadius: 2 }}>
                  <List>
                    {filteredProcesses.length === 0 ? (
                      <ListItem>
                        <ListItemText 
                          primary="No processes found" 
                          secondary="Try adjusting your search or filter criteria"
                        />
                      </ListItem>
                    ) : (
                      filteredProcesses.map((proc, idx) => (
                        <ListItem
                          key={proc.pid || idx}
                          sx={{
                            borderBottom: '1px solid #f0f0f0',
                            '&:hover': { bgcolor: 'grey.50' }
                          }}
                          secondaryAction={
                            <Box sx={{ display: 'flex', gap: 1 }}>
                              <Tooltip title="Kill Process">
                                <span>
                                  <IconButton
                                    edge="end"
                                    color="error"
                                    size="small"
                                    onClick={() => handleKillProcess(proc)}
                                    disabled={killingPid === proc.pid || blockingPid === proc.pid || !device.isOnline}
                                  >
                                    <DeleteIcon />
                                  </IconButton>
                                </span>
                              </Tooltip>
                              <Tooltip title="Block Process">
                                <span>
                                  <IconButton
                                    edge="end"
                                    color="warning"
                                    size="small"
                                    onClick={() => handleBlockProcess(proc)}
                                    disabled={killingPid === proc.pid || blockingPid === proc.pid || !device.isOnline}
                                  >
                                    <BlockIcon />
                                  </IconButton>
                                </span>
                              </Tooltip>
                              <Tooltip title="Kill & Block Process">
                                <span>
                                  <IconButton
                                    edge="end"
                                    color="secondary"
                                    size="small"
                                    onClick={() => handleKillAndBlockProcess(proc)}
                                    disabled={killingPid === proc.pid || blockingPid === proc.pid || !device.isOnline}
                                  >
                                    <StopIcon />
                                  </IconButton>
                                </span>
                              </Tooltip>
                            </Box>
                          }
                        >
                          <ListItemText
                            primary={
                              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                <Typography variant="body1" sx={{ fontWeight: 600 }}>
                                  {proc.name}
                                </Typography>
                                <Chip label={`PID: ${proc.pid}`} size="small" variant="outlined" />
                                {(localProcList || []).includes(proc.name) && (
                                  <Chip label="BLOCKED" size="small" color="error" />
                                )}
                              </Box>
                            }
                            secondary={
                              <Box sx={{ display: 'flex', gap: 2, mt: 0.5 }}>
                                <Chip 
                                  label={`CPU: ${proc.cpu}%`} 
                                  size="small" 
                                  color={proc.cpu > 80 ? 'error' : 'primary'}
                                  variant="outlined"
                                />
                                <Chip 
                                  label={`RAM: ${proc.memory} MB`} 
                                  size="small" 
                                  color={proc.memory > 100 ? 'error' : 'primary'}
                                  variant="outlined"
                                />
                              </Box>
                            }
                          />
                        </ListItem>
                      ))
                    )}
                  </List>
                </Paper>
              </Box>
            )}

            {activeTab === 1 && (
              <Box>
                <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
                  🔒 Security Settings
                </Typography>
                
                <Grid container spacing={3}>
                  <Grid xs={12} md={6}>
                    <Card sx={{ borderRadius: 3, boxShadow: 2 }}>
                      <CardContent>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                          <Typography variant="h6" sx={{ fontWeight: 600 }}>
                            Blocked Websites
                          </Typography>
                          {localBlocklist.length > 0 && (
                            <Button
                              size="small"
                              variant="outlined"
                              color="warning"
                              onClick={() => {
                                setLocalBlocklist([]);
                                onUpdateBlocklist(device, []);
                                onSendCommand(device, 'unblock_websites', {});
                              }}
                            >
                              Unblock All
                            </Button>
                          )}
                        </Box>
                        <List dense>
                          {localBlocklist.map((site, index) => (
                            <ListItem key={index}>
                              <ListItemText primary={site} />
                              <IconButton
                                size="small"
                                onClick={() => {
                                  const newList = localBlocklist.filter((_, i) => i !== index);
                                  setLocalBlocklist(newList);
                                  onUpdateBlocklist(device, newList);
                                }}
                              >
                                <DeleteIcon />
                              </IconButton>
                            </ListItem>
                          ))}
                        </List>
                        <Box sx={{ display: 'flex', gap: 1, mt: 2 }}>
                          <TextField
                            size="small"
                            placeholder="Add website to block"
                            value={newBlockItem}
                            onChange={(e) => setNewBlockItem(e.target.value)}
                            sx={{ flex: 1 }}
                          />
                          <Button
                            variant="contained"
                            onClick={() => {
                              if (newBlockItem.trim()) {
                                const newList = [...localBlocklist, newBlockItem.trim()];
                                setLocalBlocklist(newList);
                                onUpdateBlocklist(device, newList);
                                setNewBlockItem('');
                              }
                            }}
                          >
                            Add
                          </Button>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                  
                  <Grid xs={12} md={6}>
                    <Card sx={{ borderRadius: 3, boxShadow: 2 }}>
                      <CardContent>
                        <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
                          Blocked Processes
                        </Typography>
                        <List dense>
                          {localProcList.map((proc, index) => (
                            <ListItem key={index}>
                              <ListItemText primary={proc} />
                              <IconButton
                                size="small"
                                onClick={() => {
                                  const newList = localProcList.filter((_, i) => i !== index);
                                  setLocalProcList(newList);
                                  onUpdateProcList(device, newList);
                                }}
                              >
                                <DeleteIcon />
                              </IconButton>
                            </ListItem>
                          ))}
                        </List>
                        <Box sx={{ display: 'flex', gap: 1, mt: 2 }}>
                          <TextField
                            size="small"
                            placeholder="Add process to block"
                            value={newProcItem}
                            onChange={(e) => setNewProcItem(e.target.value)}
                            sx={{ flex: 1 }}
                          />
                          <Button
                            variant="contained"
                            onClick={() => {
                              if (newProcItem.trim()) {
                                const newList = [...localProcList, newProcItem.trim()];
                                setLocalProcList(newList);
                                onUpdateProcList(device, newList);
                                setNewProcItem('');
                              }
                            }}
                          >
                            Add
                          </Button>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </Box>
            )}

            {activeTab === 2 && (
              <Box>
                <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
                  ⚙️ Device Settings
                </Typography>
                
                <Grid container spacing={3}>
                  <Grid xs={12} md={6}>
                    <Card sx={{ borderRadius: 3, boxShadow: 2 }}>
                      <CardContent>
                        <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
                          Quick Actions
                        </Typography>
                        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                          <Button
                            variant="outlined"
                            startIcon={<PowerOffIcon />}
                            onClick={() => onLock(device)}
                            disabled={!device.isOnline}
                            sx={{ justifyContent: 'flex-start', py: 1.5 }}
                          >
                            Lock Screen
                          </Button>
                          <Button
                            variant="outlined"
                            startIcon={<MessageIcon />}
                            onClick={() => {
                              const message = prompt('Enter message to display:');
                              if (message) {
                                onSendCommand(device, 'show_message', { message });
                              }
                            }}
                            disabled={!device.isOnline}
                            sx={{ justifyContent: 'flex-start', py: 1.5 }}
                          >
                            Show Message
                          </Button>
                          <Button
                            variant="outlined"
                            startIcon={<RefreshIcon />}
                            onClick={() => onSendCommand(device, 'restart')}
                            disabled={!device.isOnline}
                            sx={{ justifyContent: 'flex-start', py: 1.5 }}
                          >
                            Restart Device
                          </Button>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                  
                  <Grid xs={12} md={6}>
                    <Card sx={{ borderRadius: 3, boxShadow: 2 }}>
                      <CardContent>
                        <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
                          Device Information
                        </Typography>
                        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary" component="div">Name:</Typography>
                            <Typography variant="body2" fontWeight={600} component="div">{device.name}</Typography>
                          </Box>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary" component="div">IP Address:</Typography>
                            <Typography variant="body2" fontWeight={600} component="div">{device.ip}</Typography>
                          </Box>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary" component="div">Lab:</Typography>
                            <Typography variant="body2" fontWeight={600} component="div">{device.lab || 'Unknown'}</Typography>
                          </Box>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary" component="div">Status:</Typography>
                            <Chip 
                              label={device.isOnline ? 'Online' : 'Offline'} 
                              color={device.isOnline ? 'success' : 'error'} 
                              size="small" 
                            />
                          </Box>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary" component="div">Last Seen:</Typography>
                            <Typography variant="body2" fontWeight={600} component="div">
                              {device.lastSeen ? new Date(device.lastSeen).toLocaleString() : 'Never'}
                            </Typography>
                          </Box>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </Box>
            )}

            {activeTab === 3 && (
              <Box>
                <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
                  📜 Activity Log
                </Typography>
                
                {/* Simple Test */}
                <Box sx={{ mb: 3, p: 2, bgcolor: 'lightblue', borderRadius: 1 }}>
                  <Typography variant="body2">
                    <strong>Debug Info:</strong><br/>
                    Active Tab: {activeTab}<br/>
                    Device ID: {device?._id || 'No ID'}<br/>
                    Logs Count: {logs.length}<br/>
                    Loading: {logsLoading ? 'Yes' : 'No'}
                  </Typography>
                </Box>

                {/* Simple Test Button */}
                <Button 
                  variant="contained" 
                  onClick={() => {
                    console.log('=== ACTIVITY LOG TEST ===');
                    console.log('Device:', device);
                    console.log('Device ID:', device?._id);
                    console.log('Active Tab:', activeTab);
                    
                    if (device && device._id) {
                      console.log('Fetching logs for device:', device._id);
                      setLogsLoading(true);
                      
                      fetch(`/api/logs?deviceId=${device._id}&limit=10`)
                        .then(res => {
                          console.log('Response status:', res.status);
                          return res.json();
                        })
                        .then(data => {
                          console.log('Logs data:', data);
                          setLogs(data);
                        })
                        .catch(error => {
                          console.error('Error:', error);
                          setLogs([]);
                        })
                        .finally(() => {
                          setLogsLoading(false);
                          console.log('Fetch completed');
                        });
                    } else {
                      console.log('No device ID available');
                    }
                  }}
                  sx={{ mb: 2 }}
                >
                  Test Fetch Logs
                </Button>

                {/* Loading State */}
                {logsLoading && (
                  <Box sx={{ textAlign: 'center', p: 3 }}>
                    <CircularProgress />
                    <Typography sx={{ mt: 1 }}>Loading logs...</Typography>
                  </Box>
                )}

                {/* Logs Display */}
                {!logsLoading && logs.length === 0 && (
                  <Box sx={{ textAlign: 'center', p: 3 }}>
                    <Typography color="text.secondary">No logs found</Typography>
                    <Typography variant="caption" color="text.secondary">
                      Click "Test Fetch Logs" to load logs
                    </Typography>
                  </Box>
                )}

                {/* Logs List */}
                {!logsLoading && logs.length > 0 && (
                  <Box>
                    <Typography variant="h6" sx={{ mb: 2 }}>
                      Found {logs.length} logs:
                    </Typography>
                    {logs.map((log, index) => (
                      <Box 
                        key={log._id || index}
                        sx={{ 
                          p: 2, 
                          mb: 1, 
                          border: '1px solid #ddd', 
                          borderRadius: 1,
                          bgcolor: 'white'
                        }}
                      >
                        <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                          {log.type}: {log.message}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {new Date(log.timestamp).toLocaleString()}
                        </Typography>
                      </Box>
                    ))}
                  </Box>
                )}
              </Box>
            )}
          </Box>
        </DialogContent>

        <DialogActions sx={{ p: 3, bgcolor: 'grey.50' }}>
          <Button onClick={onClose} variant="outlined" sx={{ borderRadius: 2 }}>
            Close
          </Button>
        </DialogActions>
      </Dialog>

      {/* Result Snackbars */}
      <Snackbar
        open={!!killResult}
        autoHideDuration={3000}
        onClose={() => setKillResult(null)}
      >
        <Alert 
          onClose={() => setKillResult(null)} 
          severity={killResult?.success ? 'success' : 'error'}
          sx={{ width: '100%' }}
        >
          {killResult?.message}
        </Alert>
      </Snackbar>

      <Snackbar
        open={!!blockResult}
        autoHideDuration={3000}
        onClose={() => setBlockResult(null)}
      >
        <Alert 
          onClose={() => setBlockResult(null)} 
          severity={blockResult?.success ? 'success' : 'error'}
          sx={{ width: '100%' }}
        >
          {blockResult?.message}
        </Alert>
      </Snackbar>

      {/* CSS Animations */}
      <style>
        {`
          @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
          }
        `}
      </style>
    </>
  );
}

export default DeviceDetailsModal; 