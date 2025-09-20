import React, {useState, useEffect} from 'react';
import {
  View,
  StyleSheet,
  ScrollView,
  RefreshControl,
  Alert,
} from 'react-native';
import {
  Card,
  Title,
  Paragraph,
  Text,
  Button,
  Chip,
  ActivityIndicator,
  Surface,
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {LineChart} from 'react-native-chart-kit';
import {Dimensions} from 'react-native';
import {guardianAPI} from '../services/api';
import {theme, colors} from '../styles/theme';

const screenWidth = Dimensions.get('window').width;

const DashboardScreen = ({navigation}) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const response = await guardianAPI.getDashboard();
      setDashboardData(response.data);
    } catch (error) {
      console.error('Error loading dashboard:', error);
      Alert.alert('Error', 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
  };

  const getRiskColor = riskLevel => {
    switch (riskLevel) {
      case 'high':
        return colors.risk.high;
      case 'medium':
        return colors.risk.medium;
      case 'low':
        return colors.risk.low;
      default:
        return colors.risk.minimal;
    }
  };

  const getPlatformColor = platform => {
    return colors.platforms[platform.toLowerCase()] || theme.colors.primary;
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
        <Text style={styles.loadingText}>Loading dashboard...</Text>
      </View>
    );
  }

  if (!dashboardData) {
    return (
      <View style={styles.errorContainer}>
        <Text style={styles.errorText}>Failed to load dashboard data</Text>
        <Button mode="contained" onPress={loadDashboardData}>
          Retry
        </Button>
      </View>
    );
  }

  const {children, recent_alerts, summary} = dashboardData;

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }>
      {/* Summary Cards */}
      <View style={styles.summaryContainer}>
        <Card style={styles.summaryCard}>
          <Card.Content style={styles.summaryContent}>
            <Icon name="child-care" size={24} color={theme.colors.primary} />
            <Text style={styles.summaryNumber}>{summary.total_children}</Text>
            <Text style={styles.summaryLabel}>Children</Text>
          </Card.Content>
        </Card>

        <Card style={styles.summaryCard}>
          <Card.Content style={styles.summaryContent}>
            <Icon name="notifications" size={24} color={colors.risk.medium} />
            <Text style={styles.summaryNumber}>{summary.total_alerts}</Text>
            <Text style={styles.summaryLabel}>Total Alerts</Text>
          </Card.Content>
        </Card>

        <Card style={styles.summaryCard}>
          <Card.Content style={styles.summaryContent}>
            <Icon name="warning" size={24} color={colors.risk.high} />
            <Text style={styles.summaryNumber}>{summary.high_risk_alerts}</Text>
            <Text style={styles.summaryLabel}>High Risk</Text>
          </Card.Content>
        </Card>

        <Card style={styles.summaryCard}>
          <Card.Content style={styles.summaryContent}>
            <Icon name="security" size={24} color={theme.colors.tertiary} />
            <Text style={styles.summaryNumber}>
              {summary.active_monitoring}
            </Text>
            <Text style={styles.summaryLabel}>Active</Text>
          </Card.Content>
        </Card>
      </View>

      {/* Children Overview */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Children Overview</Title>
          {children.length === 0 ? (
            <View style={styles.emptyState}>
              <Text style={styles.emptyText}>No children added yet</Text>
              <Button
                mode="contained"
                onPress={() => navigation.navigate('AddChild')}
                style={styles.addButton}>
                Add Child
              </Button>
            </View>
          ) : (
            children.map(child => (
              <Surface key={child.child_id} style={styles.childCard}>
                <View style={styles.childHeader}>
                  <Text style={styles.childName}>{child.name}</Text>
                  <Chip
                    style={[
                      styles.riskChip,
                      {backgroundColor: getRiskColor(child.current_risk_score)},
                    ]}
                    textStyle={styles.riskChipText}>
                    {child.current_risk_score > 0.7
                      ? 'High Risk'
                      : child.current_risk_score > 0.4
                      ? 'Medium Risk'
                      : 'Low Risk'}
                  </Chip>
                </View>
                <Text style={styles.childAge}>Age: {child.age}</Text>
                <Text style={styles.childPlatforms}>
                  Platforms:{' '}
                  {child.platform_accounts
                    ?.map(account => account.platform)
                    .join(', ') || 'None'}
                </Text>
                <Text style={styles.lastActivity}>
                  Last Activity:{' '}
                  {child.last_activity
                    ? new Date(child.last_activity).toLocaleDateString()
                    : 'No recent activity'}
                </Text>
                <Button
                  mode="outlined"
                  compact
                  onPress={() =>
                    navigation.navigate('ChildDetail', {childId: child.child_id})
                  }
                  style={styles.viewButton}>
                  View Details
                </Button>
              </Surface>
            ))
          )}
        </Card.Content>
      </Card>

      {/* Recent Alerts */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.cardHeader}>
            <Title style={styles.cardTitle}>Recent Alerts</Title>
            <Button
              mode="text"
              onPress={() => navigation.navigate('Alerts')}
              compact>
              View All
            </Button>
          </View>
          {recent_alerts.length === 0 ? (
            <Text style={styles.emptyText}>No recent alerts</Text>
          ) : (
            recent_alerts.slice(0, 3).map(alert => (
              <Surface key={alert.alert_id} style={styles.alertCard}>
                <View style={styles.alertHeader}>
                  <Text style={styles.alertPlatform}>
                    {alert.platform?.toUpperCase()}
                  </Text>
                  <Chip
                    style={[
                      styles.alertChip,
                      {backgroundColor: getRiskColor(alert.risk_level)},
                    ]}
                    textStyle={styles.alertChipText}>
                    {alert.risk_level}
                  </Chip>
                </View>
                <Text style={styles.alertMessage}>{alert.message}</Text>
                <Text style={styles.alertTime}>
                  {new Date(alert.created_at).toLocaleString()}
                </Text>
              </Surface>
            ))
          )}
        </Card.Content>
      </Card>

      {/* Quick Actions */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Quick Actions</Title>
          <View style={styles.quickActions}>
            <Button
              mode="contained"
              onPress={() => navigation.navigate('AddChild')}
              style={styles.actionButton}
              icon="plus">
              Add Child
            </Button>
            <Button
              mode="outlined"
              onPress={() => navigation.navigate('EducationalResources')}
              style={styles.actionButton}
              icon="school">
              Resources
            </Button>
          </View>
        </Card.Content>
      </Card>
    </ScrollView>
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
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  errorText: {
    marginBottom: 16,
    color: theme.colors.error,
    textAlign: 'center',
  },
  summaryContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  summaryCard: {
    width: '48%',
    marginBottom: 8,
  },
  summaryContent: {
    alignItems: 'center',
    paddingVertical: 16,
  },
  summaryNumber: {
    fontSize: 24,
    fontWeight: 'bold',
    color: theme.colors.primary,
    marginTop: 8,
  },
  summaryLabel: {
    fontSize: 12,
    color: theme.colors.onSurfaceVariant,
    marginTop: 4,
  },
  card: {
    marginBottom: 16,
    marginHorizontal: 16,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  emptyState: {
    alignItems: 'center',
    paddingVertical: 20,
  },
  emptyText: {
    color: theme.colors.onSurfaceVariant,
    marginBottom: 16,
  },
  addButton: {
    marginTop: 8,
  },
  childCard: {
    padding: 16,
    marginBottom: 12,
    borderRadius: 8,
  },
  childHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  childName: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  riskChip: {
    height: 24,
  },
  riskChipText: {
    fontSize: 10,
    color: 'white',
  },
  childAge: {
    fontSize: 14,
    color: theme.colors.onSurfaceVariant,
    marginBottom: 4,
  },
  childPlatforms: {
    fontSize: 14,
    color: theme.colors.onSurfaceVariant,
    marginBottom: 4,
  },
  lastActivity: {
    fontSize: 12,
    color: theme.colors.onSurfaceVariant,
    marginBottom: 12,
  },
  viewButton: {
    alignSelf: 'flex-start',
  },
  alertCard: {
    padding: 12,
    marginBottom: 8,
    borderRadius: 8,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  alertPlatform: {
    fontSize: 12,
    fontWeight: 'bold',
    color: theme.colors.primary,
  },
  alertChip: {
    height: 20,
  },
  alertChipText: {
    fontSize: 10,
    color: 'white',
  },
  alertMessage: {
    fontSize: 14,
    marginBottom: 4,
  },
  alertTime: {
    fontSize: 12,
    color: theme.colors.onSurfaceVariant,
  },
  quickActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  actionButton: {
    flex: 1,
    marginHorizontal: 8,
  },
});

export default DashboardScreen;
