import React, {useState} from 'react';
import {
  View,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native';
import {
  TextInput,
  Button,
  Card,
  Title,
  Paragraph,
  ActivityIndicator,
} from 'react-native-paper';
import {useAuth} from '../contexts/AuthContext';
import {theme} from '../styles/theme';

const RegisterScreen = ({navigation}) => {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    firstName: '',
    lastName: '',
    phone: '',
  });
  const [loading, setLoading] = useState(false);
  const {register} = useAuth();

  const handleInputChange = (field, value) => {
    setFormData(prev => ({...prev, [field]: value}));
  };

  const validateForm = () => {
    const {email, password, confirmPassword, firstName, lastName} = formData;

    if (!email || !password || !firstName || !lastName) {
      Alert.alert('Error', 'Please fill in all required fields');
      return false;
    }

    if (password !== confirmPassword) {
      Alert.alert('Error', 'Passwords do not match');
      return false;
    }

    if (password.length < 6) {
      Alert.alert('Error', 'Password must be at least 6 characters long');
      return false;
    }

    return true;
  };

  const handleRegister = async () => {
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    try {
      const {confirmPassword, ...userData} = formData;
      const result = await register(userData);
      
      if (!result.success) {
        Alert.alert('Registration Failed', result.error);
      }
    } catch (error) {
      Alert.alert('Error', 'An unexpected error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <ScrollView contentContainerStyle={styles.scrollContainer}>
        <Card style={styles.card}>
          <Card.Content>
            <Title style={styles.title}>Create Account</Title>
            <Paragraph style={styles.subtitle}>
              Join Project Guardian to protect your children online
            </Paragraph>

            <View style={styles.nameRow}>
              <TextInput
                label="First Name *"
                value={formData.firstName}
                onChangeText={value => handleInputChange('firstName', value)}
                mode="outlined"
                style={[styles.input, styles.halfInput]}
              />
              <TextInput
                label="Last Name *"
                value={formData.lastName}
                onChangeText={value => handleInputChange('lastName', value)}
                mode="outlined"
                style={[styles.input, styles.halfInput]}
              />
            </View>

            <TextInput
              label="Email *"
              value={formData.email}
              onChangeText={value => handleInputChange('email', value)}
              mode="outlined"
              keyboardType="email-address"
              autoCapitalize="none"
              autoComplete="email"
              style={styles.input}
            />

            <TextInput
              label="Phone Number"
              value={formData.phone}
              onChangeText={value => handleInputChange('phone', value)}
              mode="outlined"
              keyboardType="phone-pad"
              autoComplete="tel"
              style={styles.input}
            />

            <TextInput
              label="Password *"
              value={formData.password}
              onChangeText={value => handleInputChange('password', value)}
              mode="outlined"
              secureTextEntry
              autoComplete="password-new"
              style={styles.input}
            />

            <TextInput
              label="Confirm Password *"
              value={formData.confirmPassword}
              onChangeText={value => handleInputChange('confirmPassword', value)}
              mode="outlined"
              secureTextEntry
              autoComplete="password-new"
              style={styles.input}
            />

            <Button
              mode="contained"
              onPress={handleRegister}
              style={styles.button}
              disabled={loading}
              contentStyle={styles.buttonContent}>
              {loading ? (
                <ActivityIndicator color={theme.colors.onPrimary} />
              ) : (
                'Create Account'
              )}
            </Button>

            <View style={styles.footer}>
              <Button
                mode="text"
                onPress={() => navigation.navigate('Login')}
                compact>
                Already have an account? Sign In
              </Button>
            </View>
          </Card.Content>
        </Card>

        <View style={styles.info}>
          <Title style={styles.infoTitle}>Privacy & Security</Title>
          <Paragraph style={styles.infoText}>
            Your data is encrypted and stored securely. We never access your
            child's private conversations - only analyze patterns to detect
            potential risks while maintaining their privacy.
          </Paragraph>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
  },
  scrollContainer: {
    flexGrow: 1,
    padding: 20,
  },
  card: {
    marginTop: 40,
    marginBottom: 20,
    elevation: 4,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  subtitle: {
    color: theme.colors.onSurfaceVariant,
    marginBottom: 24,
  },
  nameRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  input: {
    marginBottom: 16,
  },
  halfInput: {
    width: '48%',
  },
  button: {
    marginTop: 8,
    marginBottom: 16,
  },
  buttonContent: {
    paddingVertical: 8,
  },
  footer: {
    alignItems: 'center',
  },
  info: {
    padding: 16,
    backgroundColor: theme.colors.primaryContainer,
    borderRadius: 8,
  },
  infoTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: theme.colors.primary,
    marginBottom: 8,
  },
  infoText: {
    color: theme.colors.onSurfaceVariant,
    lineHeight: 20,
  },
});

export default RegisterScreen;
