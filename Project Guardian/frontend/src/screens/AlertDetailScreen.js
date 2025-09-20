import React from 'react';
import {View, StyleSheet} from 'react-native';
import {Card, Title, Text} from 'react-native-paper';
import {theme} from '../styles/theme';

const AlertDetailScreen = ({route}) => {
  const {alertId} = route.params;

  return (
    <View style={styles.container}>
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.title}>Alert Details</Title>
          <Text style={styles.text}>Alert ID: {alertId}</Text>
          <Text style={styles.text}>This screen will show detailed alert information and recommended actions.</Text>
        </Card.Content>
      </Card>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
    padding: 16,
  },
  card: {
    elevation: 4,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 16,
  },
  text: {
    marginBottom: 8,
  },
});

export default AlertDetailScreen;
