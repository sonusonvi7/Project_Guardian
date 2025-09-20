import React from 'react';
import {View, StyleSheet} from 'react-native';
import {Card, Title, Text} from 'react-native-paper';
import {theme} from '../styles/theme';

const ChildDetailScreen = ({route}) => {
  const {childId} = route.params;

  return (
    <View style={styles.container}>
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.title}>Child Details</Title>
          <Text style={styles.text}>Child ID: {childId}</Text>
          <Text style={styles.text}>This screen will show detailed child information, activity logs, and risk trends.</Text>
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

export default ChildDetailScreen;
