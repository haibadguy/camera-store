import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import Storefront from './Storefront';

const Root = import.meta.env.VITE_STORE_SOURCE === 'api' ? Storefront : App;

ReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(
	<React.StrictMode>
		<Root />
	</React.StrictMode>,
);

