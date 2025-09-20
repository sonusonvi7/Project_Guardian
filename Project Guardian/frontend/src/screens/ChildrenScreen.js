import React, {useState, useEffect} from 'react';
import {View, StyleSheet, FlatList, Alert} from 'react-native';
import {
  Card,
  Title,
  Button,
  Text,
  ActivityIndicator,
  FAB,
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {guardianAPI} from '../services/api';
import {theme, colors} from '../styles/theme';

const ChildrenScreen = ({navigation}) => {
  const [children, setChildren] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadChildren();
  }, []);

  const loadChildren = async () => {
    try {
      const response = await guardianAPI.getChildren();
      setChildren(response.data.children);
    } catch (error) {
      console.error('Error loading children:', error);
      Alert.alert('Error', 'Failed to load children data');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = riskScore => {
    if (riskScore > 0.7) return colors.risk.high;
    if (riskScore > 0.4) return colors.risk.medium;
    if (riskScore > 0.1) return colors.risk.low;
    return colors.risk.minimal;
  };

  const renderChild = ({item}) => (
    <Card style={styles.childCard}>
      <Card.Content>
        <View style={styles.childHeader}>
          <Text style={styles.childName}>{item.name}</Text>
          <View style={[styles.riskIndicator, {backgroundColor: getRiskColor(item.current_risk_score || 0)}]} />
        </View>
        <Text style={styles.childAge}>Age: {item.age}</Text>
        <Text style={styles.platforms}>
          Platforms: {item.platform_accounts?.map(acc => acc.platform).join(', ') || 'None'}
        </Text>
        <Button
          mode="outlined"
          onPress={() => navigation.navigate('ChildDetail', {childId: item.child_id})}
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
        <Text style={styles.loadingText}>Loading children...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <FlatList
        data={children}
        renderItem={renderChild}
        keyExtractor={item => item.child_id}
        contentContainerStyle={styles.listContainer}
        ListEmptyComponent={
          <View style={styles.emptyState}>
            <Icon name="child-care" size={64} color={theme.colors.disabled} />
            <Text style={styles.emptyText}>No children added yet</Text>
            <Text style={styles.emptySubtext}>
              Add your first child to start monitoring their online safety
            </Text>
            <Button
              mode="contained"
              onPress={() => navigation.navigate('AddChild')}
              style={styles.addButton}>
              Add Child
            </Button>
          </View>
        }
      />
      
      <FAB
        style={styles.fab}
        icon="plus"
        onPress={() => navigation.navigate('AddChild')}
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
  childCard: {
    marginBottom: 16,
    elevation: 2,
  },
  childHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  childName: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  riskIndicator: {
    width: 12,
    height: 12,
    borderRadius: 6,
  },
  childAge: {
    fontSize: 14,
    color: theme.colors.onSurfaceVariant,
    marginBottom: 4,
  },
  platforms: {
    fontSize: 14,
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
    marginTop: 16,
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    color: theme.colors.onSurfaceVariant,
    textAlign: 'center',
    marginBottom: 24,
  },
  addButton: {
    marginTop: 8,
  },
  fab: {
    position: 'absolute',
    margin: 16,
    right: 0,
    bottom: 0,
    backgroundColor: theme.colors.primary,
  },
});

export default ChildrenScreen;
