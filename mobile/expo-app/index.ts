import { registerRootComponent } from 'expo';

// La tarea de avisos en segundo plano se define aquí, al cargar el paquete: cuando
// Android despierta la app sin interfaz, sólo corre este archivo y sus imports.
import './src/notifications';
import App from './App';

// registerRootComponent calls AppRegistry.registerComponent('main', () => App);
// It also ensures that whether you load the app in Expo Go or in a native build,
// the environment is set up appropriately
registerRootComponent(App);
