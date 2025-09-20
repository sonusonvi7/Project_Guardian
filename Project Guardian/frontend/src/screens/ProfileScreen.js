import React, {useState} from 'react';
import {View, StyleSheet, Alert} from 'react-native';
import {
  Card,
  Title,
  Text,
  Button,
  TextInput,
  ActivityIndicator,
} from 'react-native-paper';
import {useAuth} from '../contexts/AuthContext';
import {theme} from '../styles/theme';

const ProfileScreen = () => {
  const {user, logout, updateProfile} = useAuth();
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    firstName: user?.first_name || '',
    lastName: user?.last_name || '',
    phone: user?.phone || '',
  });

  const handleSave = async () => {
    setLoading(true);
    try {
      const result = await updateProfile(formData);
      if (result.success) {
        setEditing(false);
        Alert.alert('Success', 'Profile updated successfully');
      } else {
        Alert.alert('Error', result.error);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        {text: 'Cancel', style: 'cancel'},
        {
          text: 'Logout',
          style: 'destructive',
          onPress: async () => {
            await logout();
          },
        },
      ]
    );
  };

  return (
    <View style={styles.container}>
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.title}>Profile</Title>
          
          <TextInput
            label="Email"
            value={user?.email || ''}
            mode="outlined"
            disabled
            style={styles.input}
          />
          
          <TextInput
            label="First Name"
            value={formData.firstName}
            onChangeText={text => setFormData(prev => ({...prev, firstName: text}))}
            mode="outlined"
            disabled={!editing}
            style={styles.input}
          />
          
          <TextInput
            label="Last Name"
            value={formData.lastName}
            onChangeText={text => setFormData(prev => ({...prev, lastName: text}))}
            mode="outlined"
            disabled={!editing}
            style={styles.input}
          />
          
          <TextInput
            label="Phone"
            value={formData.phone}
            onChangeText={text => setFormData(prev => ({...prev, phone: text}))}
            mode="outlined"
            disabled={!editing}
            style={styles.input}
          />

          <View style={styles.buttonContainer}>
            {editing ? (
              <>
                <Button
                  mode="contained"
                  onPress={handleSave}
                  disabled={loading}
                  style={styles.button}>
                  {loading ? <ActivityIndicator color={theme.colors.onPrimary} /> : 'Save'}
                </Button>
                <Button
                  mode="outlined"
                  onPress={() => {
                    setEditing(false);
                    setFormData({
                      firstName: user?.first_name || '',
                      lastName: user?.last_name || '',
                      phone: user?.phone || '',
                    });
                  }}
                  style={styles.button}>
                  Cancel
                </Button>
              </>
            ) : (
              <Button
                mode="contained"
                onPress={() => setEditing(true)}
                style={styles.button}>
                Edit Profile
              </Button>
            )}
          </View>

          <Button
            mode="outlined"
            onPress={handleLogout}
            style={[styles.button, styles.logoutButton]}
            textColor={theme.colors.error}>
            Logout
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
  buttonContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 16,
    marginBottom: 16,
  },
  button: {
    flex: 1,
    marginHorizontal: 8,
  },
  logoutButton: {
    borderColor: theme.colors.error,
  },
});

export default ProfileScreen;
