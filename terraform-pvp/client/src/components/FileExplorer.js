import React, { useState } from 'react';

const FileExplorer = ({ files, currentFile, onFileSelect, team }) => {
  const [expandedFolders, setExpandedFolders] = useState({
    'modules': true,
    'modules/firewall': false,
    'modules/vpc': false,
    'modules/org_policies': false,
    'modules/kms': false
  });

  const toggleFolder = (folderPath) => {
    setExpandedFolders(prev => ({
      ...prev,
      [folderPath]: !prev[folderPath]
    }));
  };

  const getFileIcon = (fileName, isFolder = false) => {
    if (isFolder) return '📁';
    if (fileName.endsWith('.tf')) return '🔧';
    return '📄';
  };

  const getFileStatus = (fileName) => {
    // Updated bug status for new structure
    const bugStatus = {
      'main.tf': { bugs: 0, fixed: 0 },
      'variables.tf': { bugs: 0, fixed: 0 },
      'outputs.tf': { bugs: 0, fixed: 0 },
      'modules/vpc/main.tf': { bugs: 2, fixed: 0 },
      'modules/firewall/main.tf': { bugs: 2, fixed: 0 },
      'modules/org_policies/main.tf': { bugs: 3, fixed: 0 },
      'modules/kms/main.tf': { bugs: 1, fixed: 0 },
    };

    return bugStatus[fileName] || { bugs: 0, fixed: 0 };
  };

  // Create file tree structure
  const createFileTree = () => {
    const tree = {
      'main.tf': { type: 'file', path: 'main.tf' },
      'variables.tf': { type: 'file', path: 'variables.tf' },
      'outputs.tf': { type: 'file', path: 'outputs.tf' },
      'modules': {
        type: 'folder',
        path: 'modules',
        children: {}
      }
    };

    if (team === 'red') {
      tree.modules.children = {
        'firewall': {
          type: 'folder',
          path: 'modules/firewall',
          children: {
            'main.tf': { type: 'file', path: 'modules/firewall/main.tf' }
          }
        },
        'vpc': {
          type: 'folder',
          path: 'modules/vpc',
          children: {
            'main.tf': { type: 'file', path: 'modules/vpc/main.tf' }
          }
        }
      };
    } else {
      tree.modules.children = {
        'org_policies': {
          type: 'folder',
          path: 'modules/org_policies',
          children: {
            'main.tf': { type: 'file', path: 'modules/org_policies/main.tf' }
          }
        },
        'kms': {
          type: 'folder',
          path: 'modules/kms',
          children: {
            'main.tf': { type: 'file', path: 'modules/kms/main.tf' }
          }
        }
      };
    }

    return tree;
  };

  const renderTreeItem = (name, item, depth = 0) => {
    const isFolder = item.type === 'folder';
    const isExpanded = expandedFolders[item.path];
    const isActive = item.path === currentFile;
    const status = getFileStatus(item.path);
    const paddingLeft = depth * 16 + 8;

    return (
      <div key={item.path}>
        <div
          onClick={() => {
            if (isFolder) {
              toggleFolder(item.path);
            } else {
              onFileSelect(item.path);
            }
          }}
          className={`flex items-center justify-between py-1 px-2 cursor-pointer hover:bg-gray-700 ${
            isActive ? (team === 'red' ? 'bg-red-team-900/30' : 'bg-blue-team-900/30') : ''
          }`}
          style={{ paddingLeft: `${paddingLeft}px` }}
        >
          <div className="flex items-center space-x-2">
            {isFolder && (
              <span className="text-gray-400 text-xs">
                {isExpanded ? '▼' : '▶'}
              </span>
            )}
            <span className="text-sm">{getFileIcon(name, isFolder)}</span>
            <span className="text-white text-sm">{name}</span>
          </div>

          {!isFolder && status.bugs > 0 && (
            <div className="flex items-center space-x-1">
              <span className="text-red-400 text-xs">🐛 {status.bugs}</span>
              {status.fixed > 0 && (
                <span className="text-green-400 text-xs">✅ {status.fixed}</span>
              )}
            </div>
          )}
        </div>

        {isFolder && isExpanded && item.children && (
          <div>
            {Object.entries(item.children).map(([childName, childItem]) =>
              renderTreeItem(childName, childItem, depth + 1)
            )}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col bg-gray-800">
      <div className="p-3 border-b border-gray-700">
        <h3 className={`font-bold text-sm ${
          team === 'red' ? 'text-red-team-400' : 'text-blue-team-400'
        }`}>
          EXPLORER
        </h3>
      </div>

      <div className="flex-1 overflow-y-auto">
        <div className="py-2">
          <div className="px-3 py-1">
            <span className="text-gray-400 text-xs font-medium uppercase tracking-wide">
              {team.toUpperCase()}-TEAM
            </span>
          </div>
          {Object.entries(createFileTree()).map(([name, item]) =>
            renderTreeItem(name, item)
          )}
        </div>
      </div>

      {/* Team Instructions */}
      <div className="p-4 border-t border-gray-700">
        <div className={`p-3 rounded-lg ${
          team === 'red' 
            ? 'bg-red-team-900/20 border border-red-team-500/30'
            : 'bg-blue-team-900/20 border border-blue-team-500/30'
        }`}>
          <h4 className={`font-medium text-sm mb-2 ${
            team === 'red' ? 'text-red-team-400' : 'text-blue-team-400'
          }`}>
            🎯 YOUR MISSION
          </h4>
          <ul className="text-gray-300 text-xs space-y-1">
            {team === 'red' ? (
              <>
                <li>• Fix VPC network configuration</li>
                <li>• Resolve firewall rule conflicts</li>
                <li>• Ensure proper dependencies</li>
                <li>• Validate all syntax errors</li>
              </>
            ) : (
              <>
                <li>• Fix organization policy syntax</li>
                <li>• Correct KMS key configuration</li>
                <li>• Resolve constraint references</li>
                <li>• Validate boolean values</li>
              </>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default FileExplorer;
