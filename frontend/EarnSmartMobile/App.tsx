// App.tsx (Web-friendly)
import React, { useState } from 'react';
import { Alert, TextInput, Text, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { postFilter } from './src/api/api';

export default function App() {
  const [skillsText, setSkillsText] = useState('');
  const [jobs, setJobs] = useState<any[]>([]);
  const [count, setCount] = useState(0);

  const handleTest = () => {
    console.log('handleTest pressed');
    Alert.alert('Pressed', `Platform action - count ${count + 1}`);
    setCount(c => c + 1);
  };

  const handleApi = async () => {
    console.log('handleApi pressed');
    const skills = skillsText.split(',').map(s => s.trim()).filter(Boolean);
    console.log('skills:', skills);
    if (!skills.length) {
      Alert.alert('Validation', 'Enter skills');
      return;
    }
    try {
      const res = await postFilter(skills, 3);
      console.log('API OK', res);
      Alert.alert('API OK', `status ${res.status}, items ${Array.isArray(res.data) ? res.data.length : 0}`);
      setJobs(Array.isArray(res.data) ? res.data : []);
    } catch (err: any) {
      console.error('API ERR', err);
      Alert.alert('API Error', String(err?.message || err));
    }
  };

  return (
    <SafeAreaProvider>
      <SafeAreaView style={{ flex: 1, padding: 16 }}>
        <Text style={{ fontSize: 18 }}>API Test</Text>
        <TextInput
          placeholder="python, django"
          value={skillsText}
          onChangeText={setSkillsText}
          style={{ borderWidth: 1, padding: 8, marginVertical: 8 }}
        />
        <button onClick={handleTest}>Local test (no API)</button>
        <button onClick={handleApi}>Call /filter-jobs/</button>

        <View style={{ marginTop: 24 }}>
          {jobs.length > 0 && <Text style={{ fontWeight: 'bold' }}>Filtered Jobs:</Text>}
          {jobs.map((job, idx) => (
            <View key={idx} style={{ marginVertical: 8, padding: 8, borderWidth: 1, borderRadius: 4 }}>
              <Text style={{ fontWeight: 'bold' }}>{job.title}</Text>
              <Text>{job.company}</Text>
              <Text>{job.location}</Text>
              <a href={job.url} target="_blank" rel="noreferrer">View Job</a>
            </View>
          ))}
        </View>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}
