import React, {useState, useEffect} from 'react';
import {View, StyleSheet, FlatList, Alert} from 'react-native';
import {
  Card,
  Title,
  Text,
  Button,
  ActivityIndicator,
  Chip,
} from 'react-native-paper';
import {alertsAPI} from '../services/api';
import {theme, colors} from '../styles/theme';

const AlertsScreen = ({navigation}) => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAlerts();
  }, []);

  const loadAlerts = async () => {
    try {
      const response = await alertsAPI.getAlerts();
      setAlerts(response.data.alerts);
    } catch (error) {
      console.error('Error loading alerts:', error);
      Alert.alert('Error', 'Failed to load alerts');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = riskLevel => {
    switch (riskLevel) {
      case 'high': return colors.risk.high;
      case 'medium': return colors.risk.medium;
      case 'low': return colors.risk.low;
      default: return colors.risk.minimal;
    }
  };

  const renderAlert = ({item}) => (
    <Card style={styles.alertCard}>
      <Card.Content>
        <View style={styles.alertHeader}>
          <Text style={styles.platform}>{item.platform?.toUpperCase()}</Text>
          <Chip
            style={[styles.riskChip, {backgroundColor: getRiskColor(item.risk_level)}]}
            textStyle={styles.riskChipText}>
            {item.risk_level}
          </Chip>
        </View>
        <Text style={styles.alertMessage}>{item.message}</Text>
        <Text style={styles.alertTime}>
          {new Date(item.created_at).toLocaleString()}
        </Text>
        <Button
          mode="outlined"
          compact
          onPress={() => navigation.navigate('AlertDetail', {alertId: item.alert_id})}
          style={styles.viewButton}>
          View Details
        </Button>
      </Card.Content>
    </Card>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
        <Text style={styles.loadingText}>Loading alerts...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <FlatList
        data={alerts}
        renderItem={renderAlert}
        keyExtractor={item => item.alert_id}
        contentContainerStyle={styles.listContainer}
        ListEmptyComponent={
          <View style={styles.emptyState}>
            <Text style={styles.emptyText}>No alerts yet</Text>
            <Text style={styles.emptySubtext}>
              Alerts will appear here when potential risks are detected
            </Text>
          </View>
        }
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    color: theme.colors.onSurfaceVariant,
  },
  listContainer: {
    padding: 16,
  },
  alertCard: {
    marginBottom: 16,
    elevation: 2,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  platform: {
    fontSize: 12,
    fontWeight: 'bold',
    color: theme.colors.primary,
  },
  riskChip: {
    height: 24,
  },
  riskChipText: {
    fontSize: 10,
    color: 'white',
  },
  alertMessage: {
    fontSize: 14,
    marginBottom: 8,
  },
  alertTime: {
    fontSize: 12,
    color: theme.colors.onSurfaceVariant,
    marginBottom: 12,
  },
  viewButton: {
    alignSelf: 'flex-start',
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    color: theme.colors.onSurfaceVariant,
    textAlign: 'center',
  },
});

export default AlertsScreen;
