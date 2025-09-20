import React, {useState} from 'react';
import {View, StyleSheet, Alert} from 'react-native';
import {
  Card,
  Title,
  TextInput,
  Button,
  ActivityIndicator,
} from 'react-native-paper';
import {guardianAPI} from '../services/api';
import {theme} from '../styles/theme';

const AddChildScreen = ({navigation}) => {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    platform_accounts: [],
  });
  const [loading, setLoading] = useState(false);

  const handleSave = async () => {
    if (!formData.name || !formData.age) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    setLoading(true);
    try {
      const result = await guardianAPI.addChild(formData);
      if (result.status === 201) {
        Alert.alert('Success', 'Child added successfully', [
          {text: 'OK', onPress: () => navigation.goBack()}
        ]);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to add child');
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.title}>Add Child</Title>
          
          <TextInput
            label="Child's Name *"
            value={formData.name}
            onChangeText={text => setFormData(prev => ({...prev, name: text}))}
            mode="outlined"
            style={styles.input}
          />
          
          <TextInput
            label="Age *"
            value={formData.age}
            onChangeText={text => setFormData(prev => ({...prev, age: text}))}
            mode="outlined"
            keyboardType="numeric"
            style={styles.input}
          />

          <Button
            mode="contained"
            onPress={handleSave}
            disabled={loading}
            style={styles.button}>
            {loading ? <ActivityIndicator color={theme.colors.onPrimary} /> : 'Add Child'}
          </Button>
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
    marginBottom: 24,
  },
  input: {
    marginBottom: 16,
  },
  button: {
    marginTop: 16,
  },
});

export default AddChildScreen;
